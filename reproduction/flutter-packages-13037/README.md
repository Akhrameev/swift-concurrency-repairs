# flutter/packages #13037: StoreKit 2 `finish` never completes (illustrative case I04)

Status: outside the targeted sample and the 29-family denominator. Contributor roles (CRediT): Pavel Akhrameev, Investigation; Validation.

**Provenance and disclosure.** The script and the sanitizing step were written, and the runs executed, by Claude Code (an AI coding assistant) at Pavel Akhrameev's direction on his machine. The test is the upstream PR's own test; no Flutter source was changed. As a verification step, the same script was then rerun by hand by Pavel Akhrameev in his own terminal (`reruns/human-pavel/`); the outcomes matched.

## The case

[flutter/packages #13037](https://github.com/flutter/packages/pull/13037), merged upstream as `d0bf9548f414f10cbbad4a931840bcff9f749e88`, "Complete StoreKit 2 `finish` when the transaction is not found". `finish(id:completion:)` started an unstructured `Task` and called `completion` only when `fetchTransaction` found the transaction. For an already-finished consumable the transaction is no longer found, so the completion was never called and the Dart `Future` never completed. The repair calls `completion(.success)` on every path. This is a callback that is dropped on one branch of an unstructured `Task`.

## Result

Test: `RunnerTests/InAppPurchase2PluginTests/testFinishTransactionSucceedsWhenAlreadyFinished` (the PR's own test), run through the example app's iOS `RunnerTests` on the iPhone 17 simulator, iOS 27.2 (the table below); the same results on the iOS 26.2 runtime are in `ios-26.2/`.

| Revision | Result (5 runs) | Test time |
| --- | --- | --- |
| Faulty parent `5d345735` | failed 5/5 | 5.4 to 5.7 s |
| Repair `d0bf9548` | passed 5/5 | 0.22 to 0.45 s |
| Later upstream main `7ba5c710` (2026-12-15) | passed 5/5 | 0.08 to 0.15 s |

Every faulty failure is the same: `Asynchronous wait failed: Exceeded timeout of 5 seconds, with unfulfilled expectations: "Finishing an already finished purchase should succeed"`. The first `finish` succeeds; only the second never completes.

## Limits

- The faulty tree uses the repair's test with one `try await` kept so that it compiles against the throwing `fetchTransaction`. No production source differs from the faulty parent.
- The test checks the outcome (the completion is called within 5 seconds), not the mechanism. It is not a data race, so Thread Sanitizer was not used and would say nothing here.
- The main runs used the iOS 27.2 simulator. The same replay on the iOS 26.2 runtime, which upstream CI uses, gave the same outcomes for the faulty parent and the repair (`ios-26.2/`, AI-executed, plus a hand rerun in which one of five later-main runs failed at the test's purchase step, before the code under test).
- 5 runs per revision in each of two sessions (AI-executed, then a hand rerun); the test times differ slightly between them.
- Later upstream main differs from the repair in about two dozen files of the same package; only the test above was run there.

## Reproduce

```
reproduction/flutter-packages-13037/run.sh <flutter/packages git clone> <new scratch root> <simulator udid> <upstream main sha>
```

Needs Flutter, Xcode with an iOS 27.2 simulator runtime, and a clone containing the pinned SHAs. The faulty, repair and main trees are exported with `git archive`, so the clone's own checkout is not touched. Environment of the recorded run: `logs/environment.txt`.

## Files

`run.sh`, `sanitize_logs.py`, `results.json` (per-run results), `logs/` (sanitized), `reruns/human-pavel/` (the hand rerun, iOS 27.2) and `ios-26.2/` (the same replay on the iOS 26.2 runtime). Raw `xcodebuild` logs include a dump of the build environment, so `sanitize_logs.py` removes those lines and replaces the scratch root with `/RESEARCH_ROOT`, the home directory with `/HOME` and per-user `/var/folders` paths with `/VAR_FOLDERS`. `logs/hashes.json` records the SHA-256 of each raw and sanitized log and the number of removed lines. `logs/summary.txt` lists each run.
