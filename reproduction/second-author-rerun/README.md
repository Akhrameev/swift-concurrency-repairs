# Second-author rerun of the v1.0 replays

Status: artifacts supplied. Contributor roles (CRediT): Pavel Akhrameev, Investigation; Validation.

**Provenance and disclosure.** Executed by Claude Code (an AI coding assistant) at Pavel Akhrameev's direction on his machine, with the repository's own harness (`reproduction/install_fixtures.py` and `reproduction/run_test.py`) and the script `rerun.sh` in this folder. One run per label. As a verification step, the same script was then rerun by hand by Pavel Akhrameev in his own terminal (`reruns/human-pavel/`); all outcomes matched. Not the original machine: this rerun used macOS 26.6.2 (25G83), arm64, Apple Swift 6.4.2, Xcode 27.2 (27B52); see `logs/environment.txt` (the v1.0 record is macOS 27.2).

Each label used a fresh `git clone --shared` checkout at the pinned revision, a clean build directory, and only the test-only manifest change plus `ResearchRepro/` (`git status` showed nothing else). For NIO the pinned `reproduction/nio-Package.resolved` was copied in. Both revisions were instrumented only with the harness defaults: no sanitizer was enabled. The same eight labels under Thread Sanitizer are in the section "Sequential replays under Thread Sanitizer" below.

## Results

| Case | Revision | Exit | Result in this rerun | v1.0 record |
| --- | --- | --- | --- | --- |
| Nuke #916 faulty | `be75e5ff` | 1 | 40 issues: 20 `immediateMemoryHitKeepsTerminalEvent`, 20 `completedTaskReplaysTerminalEvent` | 20 and 20 failures |
| Nuke #916 repair | `47bc9062` | 0 | 0 issues, 2 tests pass | 0 |
| Kingfisher #2526 faulty, default | `fcf02a9a` (`-DREPRO_FAULTY`) | 1 | 100 `cancellationBeforeAttachmentIsRemembered` issues, other 2 tests pass | 100/100 |
| Kingfisher #2526 faulty, complete checking | same, plus `-strict-concurrency=complete` | 1 | 100 issues | 100/100 |
| Kingfisher #2526 repair, default and complete | `77173fa0` | 0 | 0 issues, 3 tests pass | 0/100 |
| NIO #3453 faulty | `5bf841dd` | 0 | 2 tests, 0 failures | 0 failures (not reproduced) |
| NIO #3453 repair | `d2feeaa3` | 0 | 2 tests, 0 failures | 0 failures |

All outcomes agree with the v1.0 record, including the NIO negative result: the reported interval was not reproduced on either revision, so P01 stays disputed. These are forced fixture orderings, not rates. Counts are not evidence about production frequency.

## Files

- `rerun.sh`: runs all eight labels. Usage: `rerun.sh <Nuke clone> <Kingfisher clone> <NIO clone> <new scratch root>`.
- `results.json`: revision, exit code, command, timings, issue counts and summary lines per label, plus raw and sanitized SHA-256 for each log.
- `logs/<label>.log`, `.json`, `.install.txt`: sanitized (scratch root to `/RESEARCH_ROOT`, source clones to `/RESEARCH_ROOT/src-*`, home to `/HOME`; raw and sanitized hashes differ and are both recorded).
- `logs/environment.txt`: toolchain and OS.
- `vm/`: the same eight labels rerun inside a tart VM (see below).

## Rerun inside a tart VM

The same eight labels were rerun inside a clean tart VM (`vm/`), to remove dependence on the host's installed tools and caches.

- Image: `ghcr.io/cirruslabs/macos-tahoe-xcode:27.2`, digest `sha256:f8315a2f627daf64ab2c4e11d29a4d267953902a16151ee28fcdd7185927c317`, tart 2.42.0. The VM was a clone of the pulled image. Sources came from bare mirrors of the same three clones and the harness from a shared folder; build output stayed in the guest.
- Guest: macOS **26.6.2 (25G83)**, arm64, Xcode 27.2 (27B52), Apple Swift 6.4.2. This is the **same OS as the host rerun, not the report's macOS 27.2**: no macOS 27 guest image was available, and a guest generally cannot be newer than its host. The VM adds a clean, digest-pinned environment, not a different OS.
- Executed by Claude Code at Pavel Akhrameev's direction, one run per label. `vm/run-in-vm.sh` is the wrapper executed in the guest; it calls `rerun.sh`.

Outcomes are identical to the host rerun and to the v1.0 record for every label: Nuke faulty 40 issues (20 + 20), repair 0; Kingfisher faulty 100 issues in both configurations, repair 0; NIO both revisions pass 2 of 2 (not reproduced). `vm/results.json` has per-run exit codes, issue counts, summaries and raw and sanitized SHA-256 for each log.

## Sequential replays under Thread Sanitizer

`tsan-sequential/` reruns the same eight labels with `--sanitize=thread` (`TSAN=1 rerun.sh ...`), on the host, one run per label.

- Result: 0 TSan reports in all eight runs, and the test outcomes are unchanged from the non-sanitizer rerun (Nuke faulty 40 issues, Kingfisher faulty 100, repairs and NIO 0).
- Instrumentation was active: every test binary contains `__tsan` symbols (20 for Nuke and Kingfisher, 63 for NIO; recorded per run in `tsan-sequential/results.json`).
- These fixtures impose sequential state-machine actions, so zero reports is **uninformative about concurrent schedules**. See `../tsan-mutation/` for concurrent runs where TSan does report a removed lock and stays silent on a removed latch.
- Executed by Claude Code at Pavel Akhrameev's direction; same host, toolchain and revisions as the main rerun. Verified by a hand rerun in `reruns/human-pavel/replays-tsan/` (0 TSan reports in all eight labels).

Reviewer reruns by Pavel Akhrameev in his own terminal (plain and TSan) are in `reruns/human-pavel/`; outcomes equal the runs above.
