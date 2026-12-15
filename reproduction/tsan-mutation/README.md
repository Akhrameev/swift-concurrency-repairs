# Thread Sanitizer and lifecycle mutation evidence

Status: artifacts supplied for the mutation experiment below. Contributor roles (CRediT): Pavel Akhrameev, Investigation; Validation. Separate replay logs for Nuke #916, Kingfisher #2526 and NIO #3453 are in `../second-author-rerun/`.

**Provenance and disclosure.** These runs were executed by Claude Code (an AI coding assistant) at Pavel Akhrameev's direction on his machine, using scripts it wrote and he reviewed. As a verification step, the same script was then rerun by hand by Pavel Akhrameev in his own terminal (`reruns/human-pavel/`); the outcomes matched.

## What was tested

A copy of Kingfisher's `CancellationDownloadTask` (`Sources/Networking/ImageDownloader.swift`, base `77173fa007500c701392d8376a5fa43a4aee9990`, the merge of #2526, a lock plus a remembered-cancellation latch). Source license: Kingfisher MIT, see `../../THIRD_PARTY_LICENSES/kingfisher-LICENSE`. The patches change only the component; production sources outside it are untouched.

| Variant | Patch | Change |
| --- | --- | --- |
| baseline | none | as shipped |
| lock-removed | `patches/lock-removed.patch` | the four `lock.lock()` / `lock.unlock()` calls removed; a real data race on `task` and `isCancelled` |
| latch-removed | `patches/latch-removed.patch` | lock kept, `isCancelled = true` removed; cancellations requested before attachment are forgotten, with no data race |

`patches/package-manifest.patch` adds the `ResearchRepro` test target to `Package@swift-5.9.swift` and is applied to all three variants.

## Fixture and schedule

`fixture/DefectPath.swift`. Each iteration creates a task, then calls `cancel()` and `setTask()` on the same component from two threads at once (`DispatchQueue.concurrentPerform(iterations: 2)`), then checks the invariant: the underlying task must be cancelled. 2000 iterations per run. The interleaving is not forced to one order, so the counts vary run to run and are not rate estimates for production.

## Results (3 runs per variant, `--sanitize=thread`)

| Variant | TSan data-race reports (per run) | Lost cancellations (per run) |
| --- | --- | --- |
| baseline | 0, 0, 0 | 0, 0, 0 of 2000 |
| lock-removed | 2, 2, 2 (write and read in `setTask`, lines 171-172) | 0, 0, 0 of 2000 |
| latch-removed | 0, 0, 0 | 2000, 1999, 1999 of 2000 |

Reading: removing the lock is a memory-safety defect and TSan reports it, while the lifecycle invariant still held in these runs. Removing the latch loses almost every cancellation and TSan stays silent, because every memory access is still synchronized.
Instrumentation was active: the lock-removed variant is reported in the same build configuration, and `tsan_symbols_in_test_binary=20` (`nm | grep -c __tsan`) in every run.

## Reproduce

```
reproduction/tsan-mutation/run.sh <Kingfisher git clone> <new scratch root> 3
```

Needs a clone containing `77173fa0`. SwiftPM scratch and cache paths are placed under the scratch root. Environment of the recorded runs is in `logs/environment.txt` (macOS 26.6.2 arm64, Apple Swift 6.4.2, Xcode 27.2, Swift 5.9 manifest language mode, debug build, `--sanitize=thread`, default options). Optimization was not enabled.

## Files

- `results.json`: per-run results, file hashes, redaction policy.
- `logs/*.log`: sanitized logs; `results.json` records both raw and sanitized SHA-256, and they differ because the scratch root became `/RESEARCH_ROOT` and the home path `/HOME`. `date_utc` of the first run and per-run seconds are recorded.
- `logs/environment.txt`: toolchain and OS.

Do not infer sanitizer blindness from sequential replay silence. Do not add mutation variants to the 29-family denominator.

A reviewer rerun by Pavel Akhrameev in his own terminal is in `reruns/human-pavel/` (same mutated sources, same direction of results).
