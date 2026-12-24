"""Find unresolved release placeholders, including text embedded in PDFs."""
from pathlib import Path
import re
import json
import hashlib
from pypdf import PdfReader

PLACEHOLDER = re.compile(r'\bPENDING_[A-Z0-9_]+')
EXCLUDED = {'.git', '.venv', '__pycache__', '.DS_Store'}

# Exact archived executables: retain their recorded bytes; only their executor-default token is exempt.
ARCHIVED_RUNNER_HASHES = {'reproduction/scouting-batch1/runner/replay.py': '495c386b2bd57b9b8b6602f1f0cf2a99e509b7975225c9a586415516d8cc3fbb', 'reproduction/scouting-batch1/runner-v1/replay.py': '5d70436ea5bf5d53605853b6b7ee3b168799816ea7f093990f8b21c2dc5c265f'}

def placeholder_blockers(root):
    blockers = []
    for path in sorted(Path(root).rglob('*')):
        relative = path.relative_to(root)
        if not path.is_file() or any(part in EXCLUDED for part in relative.parts):
            continue
        if path.suffix.lower() == '.pdf':
            # Do not silently skip an unreadable PDF during a release check.
            try:
                text = '\n'.join(page.extract_text() or '' for page in PdfReader(path).pages)
            except Exception as exc:
                blockers.append(f'{relative}: unable to inspect PDF: {exc}')
                continue
        else:
            try:
                text = path.read_text(encoding='utf-8')
            except UnicodeDecodeError:
                continue
        tokens = set(PLACEHOLDER.findall(text))
        expected_hash = ARCHIVED_RUNNER_HASHES.get(relative.as_posix())
        if expected_hash:
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
                blockers.append(f'{relative}: archived runner differs from pinned SHA-256; exemption denied')
            else:
                tokens.discard('PENDING_' + 'EXECUTOR')
        tokens = sorted(tokens)
        if tokens:
            blockers.append(f"{relative}: {', '.join(tokens)}")
    return blockers

def contributor_dependency_blockers(root):
    audit_path = Path(root) / 'data/contributor-artifact-audit.json'
    if not audit_path.exists():
        return []
    audit = json.loads(audit_path.read_text())
    if audit.get('errors'):
        return ['Contributor artifact audit contains unresolved errors']
    dependency = audit.get('dependency', {})
    if not dependency.get('must_be_integrated_before_release'):
        return []
    entries = dependency.get('required_files', [])
    if not entries:
        return ['Contributor dependency has no audited required-file inventory']
    missing, changed = [], []
    for entry in entries:
        path = Path(root) / entry['file']
        if not path.is_file():
            missing.append(entry['file'])
        elif hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
            changed.append(entry['file'])
    if missing or changed:
        return [f"PR #2 dependency not integrated at reviewed evidence hashes: {len(missing)} missing, {len(changed)} changed files; see data/contributor-artifact-audit.json"]
    return []

def release_blockers(root, content, publication):
    blockers = placeholder_blockers(root) + contributor_dependency_blockers(root)
    if content.get('release_stage') != 'released':
        blockers.append('report/report-content.json: release_stage must be released')
    if publication.get('status') != 'released':
        blockers.append('publication.json: status must be released')
    # Check rendered outputs too, so a stale draft PDF cannot pass with clean JSON.
    markdown = Path(root) / 'report/report.md'
    pdf = Path(root) / 'report' / f"swift-concurrency-repairs-v{content['version']}.pdf"
    for path in (markdown, pdf):
        if path.suffix == '.pdf':
            try:
                text = '\n'.join(page.extract_text() or '' for page in PdfReader(path).pages)
            except Exception as exc:
                blockers.append(f'{path.name}: unable to inspect PDF: {exc}')
                continue
        else:
            text = path.read_text()
        if 'review preparation' in text.lower():
            blockers.append(f'{path.relative_to(root)}: preparation label remains')
    return blockers
