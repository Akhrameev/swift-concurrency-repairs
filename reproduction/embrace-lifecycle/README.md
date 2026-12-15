# Embrace lifecycle probes (illustrative cases I02 and I03)

Status: outside the targeted sample and the 29-family denominator. Contributor roles (CRediT): Pavel Akhrameev, Investigation; Validation.

**Provenance and disclosure.** The probes are reviewer-written test files, written and executed by Claude Code (an AI coding assistant) at Pavel Akhrameev's direction on his machine. As a verification step, the same script was then rerun by hand by Pavel Akhrameev in his own terminal (`reruns/human-pavel/`): every probe matched in direction, with different counts. They are not part of the report's original reproduction. Pavel is the author of the proposed fix in embrace-io/embrace-apple-sdk#905 (a disclosed conflict of interest). One run per cell. Production sources are never modified: only a test file is added to each extracted tree. For revisions whose `SessionController` needs an OTel handler, two marker lines in the probe are filled in so that `startSession` does not return nil (`notStarted=0` in every row confirms it does not).

Embrace is Apache-2.0 licensed; the probes use its test support targets and are derived only in the sense that they call its public and internal test APIs. **[Ehsan]** confirm where a third-party license note should go.

## Case #632: upload operation, cancel racing completion (I03a)

Faulty `84b846298a2c949bdc105e71a856a8c3cfdafef6`, repair `3cb9067d141156d2fec61881715950f1c64323c5` (subject ends `(#632)`; the PR URL is inferred from the subject and was not opened).

| Check | Faulty | Repair |
| --- | --- | --- |
| The PR's own test `test_completionFiresExactlyOnceWhenCancelledAfterSuccess`, 5 runs (PR test file copied onto the faulty tree) | failed 5/5 | passed 5/5 |
| `embrace-632` concurrent test, 3000 iterations: double completions | 2442 | 0 |
| Same under `--sanitize=thread`: double completions, TSan reports | 2451, 0 reports | 0, 0 reports |

Completions lost: 0 in every run. The faulty window is wide because its `cancel()` never checks completion state, so these counts are not a rate estimate.

## Case #450 and PR #905: session snapshot read before the lifecycle lock (I03b and I02)

Probe `embrace-450/SessionControllerSnapshotRaceTests.swift`, 300 iterations per test:
- A: two overlapping `endSession` calls; count sessions uploaded more than once.
- B: `update(heartbeat:)` racing `endSession`; count sessions resurrected afterwards.
- C: two overlapping `startSession` calls; count sessions uploaded more than once.
- D: start once, two overlapping starts, one `endSession`; count iterations that leave a stored part with no end time (an orphaned part). D reads storage through an API missing in older revisions, so it is dropped for the parent and the #450 repair.

| Revision | A double uploads | B resurrected | C double uploads | D iterations with an open part |
| --- | --- | --- | --- | --- |
| #450 parent `8774f64d` | 0 | 0 | 0 | not run |
| #450 repair `c46178f8` | 299 | 271 | 237 | not run |
| main at probe time `40f9fc02` | 197 | 177 | 171 | 300 |
| base of #905 `5d03206c` | 143 | 199 | 277 | 232 |
| #905 head `db260368` | 0 | 0 | 0 | 0 |

**Counts vary a lot between runs** (an earlier run of the same probe gave 230, 40 and 51 on the #450 repair, and 274 for D on the #905 base). Overlap is forced by the probe, so counts are not rates and production reachability was not checked. What was stable in every run is the direction: 0 on the parent and on the #905 head, and non-zero on the revisions in between. `main at probe time` is the older head I probed first, not today's main. A one-off rerun of probe D on `main` at `4a73f09c` (2026-12-15) still left an open part in 270 of 300 iterations; its `SessionController` logic equals the probed revisions apart from imports. Next-launch recovery (`UnsentDataHandler.sendUnsentData`) handled that orphan in a one-off in-process simulation: all 270 orphans were processed, built into a payload ending at their last heartbeat, and removed from storage (300 of 300 on `main at probe time`, 265 of 265 on the #905 base). Not tested: a real app restart, a real upload, and closing of open spans. Within one process nothing closes the part. This simulation is not part of the recorded run set.

#905 status is recorded in `data/illustrative-cases.json`; it was open and unmerged when last checked and is not re-checked by these scripts.

## Reproduce

```
reproduction/embrace-lifecycle/run.sh <embrace-apple-sdk git clone> <new scratch root>
```

Needs a clone containing the pinned SHAs (the #905 head `db260368` lives on a fork branch and must be fetched). SwiftPM scratch and cache paths are under the scratch root; `--disable-sandbox` is passed. Environment of the recorded run: `logs/environment.txt` (macOS 26.6.2, arm64, Apple Swift 6.4.2, Xcode 27.2, debug builds).

## Files

`run.sh`, `embrace-632/`, `embrace-450/`, `results.json` (parsed counts, SHA-256 of raw and sanitized logs), `logs/` (sanitized: scratch root to `/RESEARCH_ROOT`, home to `/HOME`; hashes differ and both are recorded; `summary.txt` lists each cell).

A reviewer rerun by Pavel Akhrameev in his own terminal is in `reruns/human-pavel/` (same direction of results, different counts). After the runs, the probe methods in `embrace-450/` were reordered to A, B, C, D and the older-revision cut in `run.sh` was adjusted to match; no test code changed, and the reordered file gave the same results on the #450 parent (A, B, C 0 of 300; D dropped) and on the #905 head (A, B, C, D 0 of 300).
