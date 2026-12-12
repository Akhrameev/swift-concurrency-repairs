"""Find unresolved release placeholders, including text embedded in PDFs."""
from pathlib import Path
import re
from pypdf import PdfReader

PLACEHOLDER = re.compile(r'\bPENDING_[A-Z0-9_]+')
EXCLUDED = {'.git', '.venv', '__pycache__', '.DS_Store'}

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
        tokens = sorted(set(PLACEHOLDER.findall(text)))
        if tokens:
            blockers.append(f"{relative}: {', '.join(tokens)}")
    return blockers

def release_blockers(root, content, publication):
    blockers = placeholder_blockers(root)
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
