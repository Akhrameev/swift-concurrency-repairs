"""Check report/data consistency and companion integrity without executing Swift."""
from pathlib import Path
from collections import Counter
import hashlib
import importlib.util
import json
import subprocess
import argparse

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--allow-pending", action="store_true", help="Check draft integrity while reporting release blockers; never a release approval")
args = parser.parse_args()

ROOT = Path(__file__).resolve().parents[1]
def read(name):
    return json.loads((ROOT / name).read_text())

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

for path in ROOT.rglob('*.json'):
    if '.git' not in path.parts:
        json.loads(path.read_text())
ledger = read('data/case-ledger.json')['cases']
triage = read('data/detection-triage.json')
assert len(ledger) == len({case['root_id'] for case in ledger}) == 29
assert {case['root_id'] for case in ledger} == {case['root_id'] for case in triage['cases']}
assert triage['summary']['n'] == 29
assert dict(Counter(case['thread_sanitizer'] for case in triage['cases'])) == triage['summary']['tsan']
for cohort, summary in triage['cohorts'].items():
    cases = [case for case in triage['cases'] if case['cohort'] == cohort]
    assert len(cases) == summary['n']
    assert dict(Counter(case['thread_sanitizer'] for case in cases)) == summary['tsan']
assert read('data/illustrative-cases.json')['in_29_family_denominator'] is False
content = read('report/report-content.json')
assert content['version'] == read('publication.json')['version'] == '1.2'
assert content['author'] == 'Ehsan Azish and Pavel Akhrameev'
exporter = load('export_markdown', 'report/export_markdown.py')
assert (ROOT / 'report/report.md').read_text() == exporter.export(content)
original = subprocess.check_output(['git', 'show', 'v1.0.0:report/swift-concurrency-repairs-v1.0.pdf'], cwd=ROOT)
assert original == (ROOT / 'report/swift-concurrency-repairs-v1.0.pdf').read_bytes()
assert hashlib.sha256(original).hexdigest() == 'a302822eb3fcf2144022b6a03c299b52217e8def35d5d8d6c6e0368835a2585a'
v11 = (ROOT / 'report/swift-concurrency-repairs-v1.1.pdf').read_bytes()
released_v11 = subprocess.check_output([
    'git', 'show', 'ded3f709fca39ba060c74b07e7146888fcf1e19f:report/swift-concurrency-repairs-v1.1.pdf'
], cwd=ROOT)
assert v11 == released_v11, 'Released v1.1 PDF must remain byte-identical'
assert hashlib.sha256(v11).hexdigest() == '83219b1fe20ae1bd513cd0b6379cb83ca5cc7d3425c8143551c7b840ce34164a'
illustrative = load('illustrative_checks', 'tools/illustrative_checks.py')
missing = illustrative.missing_illustrative_sections(content, read('data/illustrative-cases.json')['cases'])
assert not missing, f'Illustrative cases missing report sections: {missing}'
manifest = load('update_manifest', 'tools/update_manifest.py')
assert read('MANIFEST.json') == manifest.entries(), 'Refresh MANIFEST.json after changes'
print('PASS: JSON, 29-family boundary, triage counts, author/version metadata, Markdown export, v1.0/v1.1 PDF preservation, illustrative section coverage and manifest integrity')
try:
    checks = load('release_checks', 'tools/release_checks.py')
except ImportError as exc:
    raise SystemExit(f'Release inspection dependency missing: {exc}. Install pypdf; PDF scanning cannot be skipped.')
blockers = checks.release_blockers(ROOT, content, read('publication.json'))
if blockers:
    message = 'RELEASE BLOCKED:\n' + '\n'.join(f'- {item}' for item in blockers)
    if not args.allow_pending:
        raise SystemExit(message)
    print(message)
    print('DRAFT INTEGRITY ONLY: --allow-pending does not approve a release')
else:
    print('PASS: release placeholders and preparation labels absent')
