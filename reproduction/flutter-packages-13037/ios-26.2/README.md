# Same replay on the iOS 26.2 simulator runtime

Upstream CI runs this test on iOS 26.2, so the replay was repeated there. Same script (`../run.sh`), same three revisions, same test, 5 runs each, on an iPhone 17 simulator created for this run on the iOS 26.2 runtime (23C54). The test target is built with the Xcode 27.2 simulator SDK (`iphonesimulator27.2`), so only the runtime differs from the parent run. Executed by Claude Code at Pavel Akhrameev's direction on 15 December 2026 (UTC). A hand rerun on this runtime is in `reruns/human-pavel/`: the faulty parent and the repair matched; later main passed 4 of 5, with one failure at the test's purchase step.

| Revision | iOS 26.2 (this run) | iOS 27.2 (parent folder) |
| --- | --- | --- |
| Faulty parent `5d345735` | failed 5/5, 5.6 to 7.8 s | failed 5/5, 5.4 to 5.7 s |
| Repair `d0bf9548` | passed 5/5, 0.49 to 0.66 s | passed 5/5, 0.22 to 0.45 s |
| Later upstream main `7ba5c710` | passed 5/5, 0.26 to 0.53 s | passed 5/5, 0.08 to 0.15 s |

All five faulty failures are the same timeout (the second `finish` never completes). The first two faulty runs were slower (7.5 and 7.8 s), with the first boot of the new simulator device in the same session; the later three took 5.6 to 5.8 s.

A note on 20 extra later-main runs is in `supplementary-main-runs.md`.

Files: `results.json`, `logs/` (sanitized as in the parent folder; `hashes.json` records raw and sanitized SHA-256 and the number of removed environment lines).
