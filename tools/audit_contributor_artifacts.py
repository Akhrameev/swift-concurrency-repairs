"""Read-only audit of Pavel's pinned PR #2 snapshot; does not run Swift or mutate evidence."""
from pathlib import Path
import argparse
import hashlib
import json
import re

PR_HEAD = 'd7eea65959f9f8a8a43e941ae95f0ea7fbac3ae7'

def audit(root):
    root = Path(root).resolve()
    errors, checks = [], []
    def require(ok, message):
        if not ok:
            errors.append(message)
    def read(path):
        return json.loads(path.read_text())
    def check_hash(path, metadata):
        require(path.is_file(), f'Missing {path.relative_to(root)}')
        if path.is_file():
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            require(digest == metadata['sanitized_sha256'], f'Hash mismatch: {path.relative_to(root)}')
    entries = read(root / 'MANIFEST.json')
    for entry in entries:
        path = root / entry['file']
        require(path.is_file(), f'Missing manifest file: {entry["file"]}')
        if path.is_file():
            data = path.read_bytes()
            require(len(data) == entry['bytes'] and hashlib.sha256(data).hexdigest() == entry['sha256'], f'Manifest mismatch: {entry["file"]}')
    checks.append({'check': 'contributor_manifest', 'files': len(entries)})
    replay_count = 0
    base = root / 'reproduction/second-author-rerun'
    for relative in ['results.json', 'vm/results.json', 'tsan-sequential/results.json', 'reruns/human-pavel/results.json']:
        path = base / relative
        for run in read(path)['runs']:
            logs = path.parent / run.get('set', '') / 'logs'
            for suffix in ['log', 'json', 'install.txt']:
                if suffix in run:
                    label = run['label'].removesuffix('-tsan') if suffix == 'install.txt' else run['label']
                    check_hash(logs / f'{label}.{suffix}', run[suffix])
            log = (logs / f'{run["label"]}.log').read_text()
            meta = read(logs / f'{run["label"]}.json')
            require(meta['exit_code'] == run['exit_code'] and not meta['timed_out'], f'Exit/timeout mismatch: {run["label"]}')
            require(meta['production_revision'] == run['revision'], f'Revision mismatch: {run["label"]}')
            require(log.count('recorded an issue') == run['issues'], f'Issue count mismatch: {relative} {run["label"]}')
            expected = 40 if run['label'].startswith('nuke-faulty') else 100 if run['label'].startswith('kingfisher-faulty') else 0
            require(run['issues'] == expected and run['exit_code'] == (1 if expected else 0), f'Unexpected replay outcome: {run["label"]}')
            if 'tsan_reports' in run:
                require('--sanitize=thread' in meta['command'], f'Missing TSan command flag: {run["label"]}')
                require(log.count('WARNING: ThreadSanitizer') == run['tsan_reports'] == 0, f'TSan count mismatch: {run["label"]}')
                require(run['tsan_symbols_in_test_binary'] > 0, f'No recorded instrumentation: {run["label"]}')
            replay_count += 1
    checks.append({'check': 'replay_hashes_metadata_and_log_counts', 'runs': replay_count})
    mutation_count, mutation_summary = 0, {}
    base = root / 'reproduction/tsan-mutation'
    for relative in ['results.json', 'reruns/human-pavel/results.json']:
        path = base / relative
        d = read(path)
        for filename, hashes in d.get('logs', {}).items():
            check_hash(path.parent / 'logs' / filename, hashes)
        summary = {}
        for run in d['runs']:
            variant, number = run['variant'], run['run'].removeprefix('run')
            logpath = path.parent / 'logs' / f'{variant}-{number}.log'
            if 'log' in run:
                check_hash(logpath, run['log'])
            log = logpath.read_text()
            reports = log.count('WARNING: ThreadSanitizer: data race')
            require(reports == int(run['tsan_reports']), f'Mutation TSan mismatch: {relative} {variant}-{number}')
            match = re.search(r'lostCancellations=(\d+/\d+)', log)
            require(match is not None and match[1] == run['lostCancellations'], f'Mutation lifecycle mismatch: {relative} {variant}-{number}')
            require(int(run['tsan_symbols_in_test_binary']) > 0, f'No recorded instrumentation: {variant}-{number}')
            require((reports > 0) == (variant == 'lock-removed'), f'Unexpected mutation detection: {variant}-{number}')
            lost = int(run['lostCancellations'].split('/')[0])
            require((lost > 0) == (variant == 'latch-removed'), f'Unexpected lifecycle result: {variant}-{number}')
            summary.setdefault(variant, []).append({'tsan_reports': reports, 'lost': lost})
            mutation_count += 1
        mutation_summary[relative] = summary
    checks.append({'check': 'mutation_hashes_and_log_counts', 'runs': mutation_count, 'outcomes': mutation_summary})
    embrace_count = 0
    base = root / 'reproduction/embrace-lifecycle'
    for relative in ['results.json', 'reruns/human-pavel/results.json']:
        path = base / relative
        d = read(path)
        for filename, hashes in d['logs'].items():
            check_hash(path.parent / 'logs' / filename, hashes)
            embrace_count += 1
        for variant, result in d['results']['e632'].items():
            for i, expected in enumerate(result['pr_test_5_runs'], 1):
                log = (path.parent / 'logs' / f'e632-{variant}-pr-test-{i}.log').read_text()
                require(re.search(r'Test Case .*' + expected, log) is not None, f'Embrace upstream test mismatch: {relative} {variant}-{i}')
            for mode in ['concurrent', 'concurrent_tsan']:
                name = f'e632-{variant}-concurrent' + ('-tsan' if mode.endswith('tsan') else '') + '.log'
                text = (path.parent / 'logs' / name).read_text()
                match = re.search(r'REPLAY-RESULT iterations=(\d+) single=(\d+) double=(\d+) lost=(\d+)', text)
                require(match is not None, f'Missing completion measurement: {name}')
                if match:
                    require(dict(zip(['iterations','single','double','lost'], map(int, match.groups()))) == {k:result[mode][k] for k in ['iterations','single','double','lost']}, f'Completion count mismatch: {relative} {name}')
                if mode.endswith('tsan'):
                    require(text.count('WARNING: ThreadSanitizer') == result[mode]['tsan_reports'] == 0, f'Embrace sanitizer mismatch: {name}')
        for variant, result in d['results']['e450'].items():
            text = (path.parent / 'logs' / f'e450-{variant}.log').read_text()
            for letter, field, label in [('A','A_double_uploads','doubleUploads'), ('B','B_resurrected','resurrected'), ('C','C_double_uploads','doubleUploads'), ('D','D_iterations_with_open_part','iterationsWithOpenPart')]:
                value = result.get(field, result.get(letter, {}).get(label))
                if value is None:
                    continue
                match = re.search(fr'REPLAY-450 {letter} {label}=(\d+)/(\d+).*?notStarted=(\d+)', text)
                require(match is not None and tuple(map(int, match.groups())) == (value, result.get('iterations', d.get('iterations', {}).get('e450 each probe')), 0), f'Snapshot count/setup mismatch: {relative} {variant} {letter}')
    checks.append({'check': 'embrace_log_hashes_and_recorded_measurements', 'logs': embrace_count})
    return {'reviewed_pr': 'https://github.com/EhsanAzish80/swift-concurrency-repairs/pull/2', 'reviewed_head': PR_HEAD, 'audit_date': '2026-12-15', 'mode': 'static scripts, JSON and sanitized-log audit; not a new Swift execution', 'dependency': {'must_be_integrated_before_release': True, 'required_files': [entry for entry in entries if any(entry['file'].startswith('reproduction/' + folder + '/') for folder in ['tsan-mutation', 'second-author-rerun', 'embrace-lifecycle'])]}, 'checks': checks, 'errors': errors, 'limitations': ['Raw logs and executed binaries were not supplied; their declared hashes and nm symbol counts cannot be independently reconstructed.', 'The VM digest and execution identity are contributor provenance, not verified by downloading the VM.', 'Embrace snapshot methods print measurements rather than assert invariants; shell/test exit 0 alone is not evidence of lifecycle correctness.', 'The contributor reports reordering the snapshot probe after execution; original executed-file hashes are not retained.', 'One-off next-launch recovery simulations are not in the recorded run set and are excluded from report findings.']}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True, help='Extracted pinned contributor snapshot, not the current v1.1 branch')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = audit(args.root)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'errors': result['errors'], 'checks': [{'check': c['check'], 'count': c.get('runs', c.get('files', c.get('logs')))} for c in result['checks']]}, indent=2))
    raise SystemExit(bool(result['errors']))
