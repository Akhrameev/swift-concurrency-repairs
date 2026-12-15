# Reviewer rerun of the Embrace lifecycle probes

Run by Pavel Akhrameev in his own terminal, 14 December 2026 (UTC), with `reproduction/embrace-lifecycle/run.sh` against a local `embrace-apple-sdk` clone and a new scratch directory. One run per cell.

The exact counts differ widely from the AI-executed run because the probes force an overlap and are not rates. Compare the direction, not the counts.

## #632 (upload cancel vs completion), PR's own test and 3000 concurrent iterations

| | This rerun | AI-executed run |
|---|---|---|
| Faulty `84b84629`, PR's own test, 5 runs | failed 5/5 | failed 5/5 |
| Repair `3cb9067d`, PR's own test, 5 runs | passed 5/5 | passed 5/5 |
| Faulty, concurrent, double completions | 2412 | 2442 |
| Faulty, concurrent under TSan, double / TSan reports | 2385 / 0 | 2451 / 0 |
| Repair, concurrent, plain and TSan, double / TSan reports | 0 / 0 | 0 / 0 |

## #450 and PR #905 (300 iterations per probe)

| Revision | A double uploads | B resurrected | C double uploads | D open part |
|---|---|---|---|---|
| parent `8774f64d` | 0 | 0 | 0 | not run |
| #450 repair `c46178f8` | 212 | 125 | 172 | not run |
| main at probe time `40f9fc02` | 18 | 29 | 219 | 300 |
| #905 base `5d03206c` | 39 | 196 | 222 | 287 |
| **#905 head `db260368`** | **0** | **0** | **0** | **0** |

Same pattern as the AI-executed run: 0 on the parent and on the #905 head, non-zero in between, and probe D at or near 300 on main-at-probe and the #905 base. Single counts moved a lot (A on main-at-probe was 18 here and 197 in the AI-executed run), so cite the direction or a range.

Environment: macOS 26.6.2 arm64, Apple Swift 6.4.2, Xcode 27.2 (`logs/environment.txt`). Logs are sanitized (scratch root `/RESEARCH_ROOT`, source clone `/RESEARCH_ROOT/src-embrace-apple-sdk`, home `/HOME`); `results.json` records raw and sanitized SHA-256. A first attempt with a wrong clone path (not a git repository) failed immediately and is not included.
