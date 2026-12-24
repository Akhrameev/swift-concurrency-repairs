# v1.2 scouting batch 1: paired replays

Three scouting candidates from `SCOUTING.md`, each replayed on the faulty parent and the repair with the repair's own regression test, 5 runs per revision. All runs executed by hand by Ehsan Azish on 24 December 2026 (Mac13,1, M1 Max, macOS 27.3, Xcode 27.3, Swift 6.4.4). The runner was written by Claude (an AI assistant) and run unmodified per case; Ehsan ran every command in his own terminal.

| Case | Theme | Result | Folder |
| --- | --- | --- | --- |
| supabase-swift #1578 | d: actor reentrancy | **Reproduced**: 3 tests failed 5/5 on the parent at the same expectations, passed 5/5 on the repair | `supabase-1578/` |
| swift-service-lifecycle #177 | c: TaskGroup cancellation | **Reproduced**: hang 5/5 and lost error 5/5 on the parent; repair and upstream main pass 5/5 | `service-lifecycle-177/` |
| supabase-swift #1428 | c: registration window | **Leak not reproduced**: only the by-construction precondition fails on the parent | `supabase-1428/` |

These are candidates for illustrative cases I05 (#1578) and I06 (#177) in v1.2. They are outside the targeted sample and the 29-family denominator. Promotion into the report, and review by the second author, happen on the `v1.2` branch, not here.

I05 and I06 were independently rerun by Pavel Akhrameev (second author), 24 December 2026: `supabase-1578/reruns/human-pavel/` and `service-lifecycle-177/reruns/human-pavel/`. Every outcome and failure line matches Ehsan's run. The negative result (supabase-1428) was also rerun for completeness, `supabase-1428/reruns/human-pavel/`; same outcome and failing line, not going into the report.

## Rules the runner enforces

- Each revision is exported with `git archive`; no checkout is modified. No production source is changed.
- Faulty trees get only the repair's test file, plus, for #1428, the repair's read-only `listenerCount` accessor (`runner/patches/`). Every overlaid or patched file's SHA-256 is in each `results.json` and matches the upstream blob.
- Timeouts, crashes and runs in which no test executed are recorded as such, never as passes. Nothing was rerun until green.
- Logs are sanitized (research root → `/RESEARCH_ROOT`, home → `/HOME`, `/var/folders/...` → `/VAR_FOLDERS`); `logs/hashes.json` records raw and sanitized SHA-256.

## Run history

1. **Run 1** (07:43–07:56 UTC), runner v1 (`runner-v1/`, `replay.py` SHA-256 `5d70436e…`): all three cases. The supabase results are from this run. The swift-service-lifecycle filter used `.` between class and test; XCTest IDs on macOS use `/`, so no test ran in any lifecycle invocation. Recorded in `service-lifecycle-177/first-run-no-tests/`.
2. **Run 2** (08:05 UTC), runner v2 (`runner/`, `replay.py` SHA-256 `495c386b…`): swift-service-lifecycle only, with the corrected filter. v2 also records why a build fell back from the pinned `Package.resolved`; that change affects bookkeeping only.

## Files

`runner/` (v2: `replay.py`, `cases.json`, `patches/`, `RUNNER.md`), `runner-v1/` (as run first), one folder per case with `README.md`, `results.json`, `summary.txt` and `logs/`.

Reproduce: `python3 runner/replay.py --root <new scratch folder> [--cases <id>]`.
