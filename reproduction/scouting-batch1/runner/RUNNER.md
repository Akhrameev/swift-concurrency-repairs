# v1.2 scouting batch 1: paired replays

Three upstream fixes, each replayed on the faulty parent and on the repair with the repair's own regression test. Prepared 24 December 2026 for *What Swift Concurrency Repairs Actually Guarantee* v1.2. Results go into `v1.2-scouting` first, not into the report.

| Case | Theme | Fix | What the test checks |
| --- | --- | --- | --- |
| `service-lifecycle-177` | c: TaskGroup cancellation | [swift-service-lifecycle #177](https://github.com/swift-server/swift-service-lifecycle/pull/177) | `cancelOnGracefulShutdown` under task cancellation whose operation finishes later: it must return, and keep the operation's own error instead of a `CancellationError` from the shutdown watcher. |
| `supabase-1578` | d: actor reentrancy | [supabase-swift #1578](https://github.com/supabase/supabase-swift/pull/1578) | A subscribe parked across a suspension point resumes after a reset and a replacement subscribe; it must not overwrite the replacement's `joinRef`, send a second `phx_join`, or lose the typed server-close error. |
| `supabase-1428` | c: stream termination / registration window | [supabase-swift #1428](https://github.com/supabase/supabase-swift/pull/1428) | `authStateChanges` cancelled before its registration `Task` runs must not leak the listener. |

## Run (macOS, Xcode 27.x)

```
python3 replay.py --root ~/replay-batch1-run --executor "Ehsan Azish, by hand"
```

- `--root` is a new scratch folder outside any project. Clones, exported trees and raw logs go there.
- One case at a time: `--cases service-lifecycle-177` (fastest, start here), `supabase-1578`, `supabase-1428`.
- 5 runs per revision and test. Expect roughly 30–60 minutes in total, mostly the two-package supabase builds.
- When it finishes it prints a table and the path of `replay-batch1-results.zip`. Send that zip back.

## What is changed, and what is not

- No production source is changed on any revision.
- Faulty trees get the repair's test file (`overlay_paths` in `cases.json`). The other test files are identical between parent and repair.
- `supabase-1428` also gets one observational patch: the repair's 4-line read-only `listenerCount` accessor, byte-identical to the upstream hunk (`patches/`).
- Every overlaid or patched file's SHA-256 is recorded in `results.json`.

## Reading the results

- A timeout, a crash, or a run where no test executed is its own outcome, never a pass. Nothing is retried until green.
- `supabase-1428`: the test's first expectation (one listener right after creating the stream) fails on the parent by construction, because the parent registers inside a `Task`. The leak is shown only by the second expectation (zero listeners after cancelling). Check `issue_lines` in `results.json` for which expectation failed.
- `supabase-1578`: on the parent the access-token lookup the test parks on sits inside `performJoin`, after `joinRef` is written. The repair moved it ahead of a cancellation check. So the gate parks at a different point on the parent; that difference is part of what the fix changed.
- `service-lifecycle-177` is also run on current upstream main, where #181 renamed the tests to `testCancelWhenGracefulShutdownSurvives*`. The supabase tests no longer exist under those names on main, so main is not run for them.
- "Did not reproduce" (parent passes) is a valid result and is kept.

## Files

`replay.py` (runner, Python standard library only), `cases.json` (revisions, overlays, tests, timeouts), `patches/` (observational parent patch). Output under `--root/out/<case>/`: `results.json`, `summary.txt`, `logs/` (sanitized: research root → `/RESEARCH_ROOT`, home → `/HOME`, `/var/folders/...` → `/VAR_FOLDERS`) with `hashes.json` of raw and sanitized logs, and `environment.txt`.
