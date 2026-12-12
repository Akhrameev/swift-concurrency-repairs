"""Refresh the companion manifest, excluding Git internals and the manifest itself."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]

def entries():
    result = []
    for path in sorted(ROOT.rglob('*')):
        relative = path.relative_to(ROOT)
        if not path.is_file() or any(part in {'.git', '.venv', '__pycache__', '.DS_Store'} for part in relative.parts) or relative.as_posix() == 'MANIFEST.json':
            continue
        data = path.read_bytes()
        result.append({'file': relative.as_posix(), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)})
    return sorted(result, key=lambda item: item['file'])

if __name__ == '__main__':
    (ROOT / 'MANIFEST.json').write_text(json.dumps(entries(), indent=2) + '\n')
