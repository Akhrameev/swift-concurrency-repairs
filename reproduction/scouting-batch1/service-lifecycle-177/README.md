# swift-server/swift-service-lifecycle #177: cancelOnGracefulShutdown hangs or loses the operation's error (candidate I06)

Status: reproduced. Outside the targeted sample and the 29-family denominator. Scouting candidate S06, theme c (TaskGroup cancellation).

## The case

[swift-server/swift-service-lifecycle #177](https://github.com/swift-server/swift-service-lifecycle/pull/177), "`cancelOnGracefulShutdown` hangs, if cancellation is not immediately", repair `d7fe0e731499a8dcce53bf4cbbc812c8e565d3a7`, first parent `3a186eae18cc7349cc33f5b67a08ad0826136561`, merged 2024-02-22. Fix author Fabian Fett. Neither report author had a role in it.

`cancelOnGracefulShutdown` runs the caller's operation and a shutdown watcher as two children of one throwing task group. On the parent, when the task is cancelled the watcher throws `CancellationError` immediately, so `group.next()` delivers that error even though the operation is still running and will finish, or throw its own error, later. The repair makes the watcher return a reason (`.cancelled` or `.gracefulShutdown`) instead of throwing, and then waits for the operation's own outcome.

The obligation: when one child finishes because of cancellation, the operation's eventual result or error still belongs to the caller.

## Result

Upstream tests added by the fix, `swift test --skip-build --filter`, 5 runs per revision, external timeout 120 s. Executed by hand by Ehsan Azish on 24 December 2026, Mac13,1 (M1 Max), macOS 27.3, Xcode 27.3, Swift 6.4.4 (`logs/environment.txt`).

| Test | Faulty parent `3a186eae` | Repair `d7fe0e73` | Upstream main `41bfb861` (2026-12-24) |
| --- | --- | --- | --- |
| `testCancelOnGracefulShutdownSurvivesCancellation` | **hung 5/5**, killed at 120 s | passed 5/5, 0.50–0.62 s | passed 5/5, 0.51–0.52 s |
| `testCancelOnGracefulShutdownSurvivesErrorThrown` | failed 5/5: the error thrown was not the operation's `MyError` (line 398), 4.9–5.7 s | passed 5/5, 0.50–0.53 s | passed 5/5, 0.51–0.52 s |

On main the tests are named `testCancelWhenGracefulShutdownSurvives*` (renamed by #181); the filter matches both names.

## Limits

- Faulty tree = parent sources unchanged + the repair's `GracefulShutdownTests.swift` (SHA-256 in `results.json`, equal to the upstream blob). The repair only appends the two tests and their test-local helpers, which use public API present on the parent.
- The hung runs printed nothing before the timeout killed them (output was still buffered), so the logs show that the test did not finish, not where it waited. The second test, from the same build, ran and reported normally in every faulty run.
- For the error test, the logs show the thrown error was not `MyError`; that it was the watcher's `CancellationError` comes from reading the parent source, not from the log.
- The test uses a deliberate 500 ms uncancellable delay. This is a constructed ordering, not a production rate.
- `first-run-no-tests/`: the first attempt used an XCTest filter with a `.` separator; macOS test IDs use `Class/test`, so no test ran in any of the 30 invocations. The runner recorded "no test ran", not a pass. The filter was corrected and the case rerun; only the rerun is evidence.

## Reproduce

`reproduction/scouting-batch1/runner/replay.py --root <scratch> --cases service-lifecycle-177` (see `../README.md`).
