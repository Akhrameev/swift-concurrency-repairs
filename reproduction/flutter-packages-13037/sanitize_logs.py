#!/usr/bin/env python3
"""Sanitize raw xcodebuild logs for publication.

Usage: sanitize_logs.py <raw logs dir> <output dir> <scratch root> <home dir>

Drops every line of the build-environment dump that xcodebuild prints in failing runs
(`export NAME=...`, `setenv NAME ...`, `NAME=...`), because it can contain unrelated
shell secrets. Replaces the scratch root with /RESEARCH_ROOT, the home directory with
/HOME and per-user /var/folders paths with /VAR_FOLDERS. Writes hashes.json with the
SHA-256 of each raw and sanitized log. Review the output before publishing.
"""
import glob, hashlib, json, os, re, sys

raw_dir, out_dir, scratch, home = sys.argv[1:5]
os.makedirs(out_dir, exist_ok=True)
rules = [(re.escape(scratch).replace('/tmp/', '/(?:private/)?tmp/', 1), '/RESEARCH_ROOT'),
         (re.escape(home), '/HOME'),
         (r'/(?:private/)?var/folders/[^/\s]+/[^/\s]+', '/VAR_FOLDERS')]
env_line = re.compile(r'^\s*(export |setenv |[A-Z][A-Z0-9_]{2,}=)')
hashes = {}
for f in sorted(glob.glob(os.path.join(raw_dir, '*'))):
    raw = open(f, 'rb').read()
    lines = raw.decode('utf-8', 'replace').split('\n')
    kept = [l for l in lines if not env_line.match(l)]
    text = '\n'.join(kept)
    for pat, rep in rules:
        text = re.sub(pat, rep, text)
    out = text.encode()
    open(os.path.join(out_dir, os.path.basename(f)), 'wb').write(out)
    hashes[os.path.basename(f)] = {
        'raw_sha256': hashlib.sha256(raw).hexdigest(),
        'sanitized_sha256': hashlib.sha256(out).hexdigest(),
        'env_lines_removed': len(lines) - len(kept)}
json.dump(hashes, open(os.path.join(out_dir, 'hashes.json'), 'w'), indent=1)
