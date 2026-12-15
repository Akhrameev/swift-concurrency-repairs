# Supplementary: 20 extra runs of later upstream main on iOS 26.2 (and 20 on iOS 27.2)

Not part of the recorded run sets (`results.json` in this folder and in `reruns/human-pavel/`). Added to learn whether the purchase-step failure seen in run 5 of the hand rerun repeats.

Run by Pavel Akhrameev in his own terminal, 15 December 2026 (UTC), reusing the already built later-main tree (`7ba5c710`) and derived data from the hand rerun, on the same iOS 26.2 simulator device, with the same `xcodebuild test` command as `run.sh` and the same single test. Sequential, 20 runs. No log files are included, only the summary lines below; the two failed runs were checked for the failure message by hand.

| Outcome | Runs |
| --- | --- |
| Passed | 18 |
| Failed at the test's own first `purchase` call (`Purchase should NOT fail. Failed with unknown`; StoreKit log `Missing transaction data for purchase`) | 2 (runs 4 and 6, 0.27 and 0.37 s) |
| Failed with the 5-second second-`finish` timeout | 0 |

The two failures have the same signature as run 5 of the hand rerun, and in all three the second `finish` was never reached. Together with the recorded runs, later main on iOS 26.2 had 3 purchase-step failures in 30 runs (1 in 10 recorded, 2 in 20 supplementary) and no timeout. So the purchase-step failure repeats at a low rate on this runtime. This note does not show its cause. No other recorded run in `reproduction/flutter-packages-13037/` (the iOS 27.2 runs, and the repair and faulty runs on iOS 26.2) failed at the purchase step.

## The same 20 runs on iOS 27.2

The same loop (same built tree, same single test, same command) was then run 20 times on the iPhone 17 simulator device on the iOS 27.2 runtime (`com.apple.CoreSimulator.SimRuntime.iOS-27-2`), executed by Claude Code at Pavel Akhrameev's direction. All 20 passed (`Executed 1 test, with 0 failures` in each). With the 10 recorded later-main runs on iOS 27.2, that is 0 purchase-step failures in 30 later-main runs on iOS 27.2, against 3 in 30 on iOS 26.2. The two figures are from one machine and one session day, so they show a difference on this setup and not a rate for either runtime.

## Upstream context (checked 15 December 2026)

`upstream/main` had not moved since `7ba5c710` when this was checked. The purchase step of this test suite is a known flaky area upstream: flutter/flutter#193451 reported `SKTestSession` purchases that never complete in `InAppPurchase2PluginTests` (a 5-second timeout, retry passes; closed by flutter/packages#13213), and flutter/packages#13279 and #13048 are further flake fixes. The symptom here differs: the purchase returns at once with `unknown` instead of timing out. I found no open issue with that message. This note does not claim a cause, and no upstream report was filed.

Summary lines as printed:

```
main-extra 1: exit=0 ok wall=44s
main-extra 2: exit=0 ok wall=24s
main-extra 3: exit=0 ok wall=36s
main-extra 4: exit=65 Purchase should NOT fail wall=49s
main-extra 5: exit=0 ok wall=32s
main-extra 6: exit=65 Purchase should NOT fail wall=46s
main-extra 7: exit=0 ok wall=33s
main-extra 8: exit=0 ok wall=22s
main-extra 9: exit=0 ok wall=40s
main-extra 10: exit=0 ok wall=43s
main-extra 11: exit=0 ok wall=56s
main-extra 12: exit=0 ok wall=22s
main-extra 13: exit=0 ok wall=24s
main-extra 14: exit=0 ok wall=21s
main-extra 15: exit=0 ok wall=21s
main-extra 16: exit=0 ok wall=22s
main-extra 17: exit=0 ok wall=22s
main-extra 18: exit=0 ok wall=21s
main-extra 19: exit=0 ok wall=22s
main-extra 20: exit=0 ok wall=22s
```
