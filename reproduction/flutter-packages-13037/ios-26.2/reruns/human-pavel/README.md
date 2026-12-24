# Reviewer rerun of flutter/packages #13037 on the iOS 26.2 runtime

Run by Pavel Akhrameev in his own terminal, 15 December 2026 (UTC), with `reproduction/flutter-packages-13037/run.sh` against a local `flutter/packages` clone and a new scratch directory, on the same iOS 26.2 simulator device as the AI-executed run in `../../`. 5 runs per revision.

| Revision | This rerun | AI-executed run (iOS 26.2) |
| --- | --- | --- |
| Faulty parent `5d345735` | failed 5/5, 5.5 to 6.4 s | failed 5/5, 5.6 to 7.8 s |
| Repair `d0bf9548` | passed 5/5, 0.72 to 1.29 s | passed 5/5, 0.49 to 0.66 s |
| Later upstream main `7ba5c710` | passed 4/5, 0.21 to 0.47 s; **run 5 failed** | passed 5/5, 0.26 to 0.53 s |

All five faulty failures are the same timeout (the second `finish` never completes).

**Run 5 on later upstream main failed for a different reason.** It failed after 0.31 s at the test's own first `purchase` call (`Purchase should NOT fail. Failed with unknown`; the StoreKit log says `Missing transaction data for purchase`). The second `finish`, which the case is about, was never reached. It is recorded here as found and not rerun or removed. It is one failure in 30 runs on this runtime (15 AI-executed, 15 by hand) and none in the 30 recorded runs on iOS 27.2. It looks like a purchase-step failure in the test setup, not the defect, but this folder does not show why it happened.

The extra runs described in `../../supplementary-main-runs.md` found two more purchase-step failures in 20 later-main runs and no timeout.

The environment is identical to the AI-executed run's except for the date (`logs/environment.txt`).

Files: `results.json`, `logs/` (sanitized as in the parent folders; `hashes.json` records raw and sanitized SHA-256 and the number of removed environment lines).
