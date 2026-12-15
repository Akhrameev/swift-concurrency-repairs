# Reviewer rerun of flutter/packages #13037

Run by Pavel Akhrameev in his own terminal, 15 December 2026 (UTC), with `reproduction/flutter-packages-13037/run.sh` against a local `flutter/packages` clone and a new scratch directory. 5 runs per revision, same simulator and revisions as the AI-executed run.

| Revision | This rerun | AI-executed run |
| --- | --- | --- |
| Faulty parent `5d345735` | failed 5/5, 5.3 to 5.8 s | failed 5/5, 5.4 to 5.7 s |
| Repair `d0bf9548` | passed 5/5, 0.25 to 0.32 s | passed 5/5, 0.22 to 0.45 s |
| Later upstream main `7ba5c710` | passed 5/5, 0.11 to 0.23 s | passed 5/5, 0.08 to 0.15 s |

All five faulty failures are the same timeout as in the AI-executed run (the second `finish` never completes). The environment is identical to the recorded one except that the simulator was already booted (`logs/environment.txt`).

Files: `results.json`, `logs/` (sanitized the same way as the parent folder; `hashes.json` records raw and sanitized SHA-256 and the number of removed environment lines).
