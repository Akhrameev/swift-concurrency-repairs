"""Exercise the release gate with temporary source and PDF artifacts."""
from pathlib import Path
import tempfile
import unittest
import hashlib
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "report"))
from export_markdown import version_line
from reportlab.pdfgen import canvas
from release_checks import placeholder_blockers, release_blockers

class ReleaseChecksTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'report').mkdir()
        self.content = {'version': '1.1', 'release_stage': 'released'}
        self.publication = {'status': 'released'}
        self.write_outputs('Technical report, version 1.1')

    def write_outputs(self, text):
        (self.root / 'report/report.md').write_text(text)
        pdf = canvas.Canvas(str(self.root / 'report/swift-concurrency-repairs-v1.1.pdf'))
        pdf.drawString(40, 800, text)
        pdf.save()

    def test_source_placeholder_blocks(self):
        token = 'PENDING_' + 'EXAMPLE'
        (self.root / 'CITATION.cff').write_text('# optional orcid: ' + token)
        self.assertTrue(any(token in b for b in placeholder_blockers(self.root)))

    def test_pdf_only_placeholder_blocks(self):
        token = 'PENDING_' + 'PDF_ONLY'
        self.write_outputs(token)
        (self.root / 'report/report.md').write_text('clean source')
        self.assertTrue(any('.pdf:' in b and token in b for b in placeholder_blockers(self.root)))

    def test_preparation_state_and_stale_outputs_block(self):
        self.content['release_stage'] = 'preparation'
        self.publication['status'] = 'review preparation; not released'
        self.write_outputs('Technical report, version 1.1 (review preparation)')
        blockers = release_blockers(self.root, self.content, self.publication)
        self.assertEqual(len(blockers), 4)

    def test_release_version_line_drops_qualifier(self):
        content = {'version': '1.1', 'date': '2026-12-12', 'release_stage': 'preparation'}
        self.assertIn('(review preparation)', version_line(content))
        content['release_stage'] = 'released'
        self.assertEqual(version_line(content), 'Technical report, version 1.1 | 12 December 2026')

    def test_unmerged_or_changed_contributor_evidence_blocks(self):
        (self.root / 'data').mkdir()
        data = b'reviewed contributor evidence'
        relative = 'reproduction/supplied.log'
        entry = {'file': relative, 'sha256': hashlib.sha256(data).hexdigest()}
        audit = {'errors': [], 'dependency': {'must_be_integrated_before_release': True, 'required_files': [entry]}}
        (self.root / 'data/contributor-artifact-audit.json').write_text(json.dumps(audit))
        self.assertIn('1 missing', release_blockers(self.root, self.content, self.publication)[0])
        evidence = self.root / relative
        evidence.parent.mkdir()
        evidence.write_bytes(data)
        self.assertEqual(release_blockers(self.root, self.content, self.publication), [])
        evidence.write_bytes(b'unreviewed changes')
        self.assertIn('1 changed', release_blockers(self.root, self.content, self.publication)[0])

    def test_clean_release_passes(self):
        self.assertEqual(release_blockers(self.root, self.content, self.publication), [])

if __name__ == '__main__':
    unittest.main()
