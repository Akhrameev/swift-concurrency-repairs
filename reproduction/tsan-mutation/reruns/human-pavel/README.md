# Reviewer rerun of the TSan mutation experiment

Run by Pavel Akhrameev in his own terminal, 14 December 2026 (UTC), with `reproduction/tsan-mutation/run.sh` and a new scratch directory (3 runs per variant, `--sanitize=thread`).

| Variant | TSan reports (3 runs) | Lost cancellations (3 runs, of 2000) |
|---|---|---|
| baseline | 0, 0, 0 | 0, 0, 0 |
| lock-removed | 4, 4, 2 | 0, 0, 0 |
| latch-removed | 0, 0, 0 | 1997, 1998, 1999 |

The SHA-256 of each mutated source copy equals the AI-executed run's, so both runs tested the same bytes. Every run had 20 `__tsan` symbols in the test binary. Report counts and lost counts vary from run to run (lock-removed gave 2, 2, 2 in the AI-executed run); the direction is the same.

Environment: macOS 26.6.2 arm64, Apple Swift 6.4.2, Xcode 27.2 (`logs/environment.txt`). Logs are sanitized (scratch root `/RESEARCH_ROOT`, source clone `/RESEARCH_ROOT/src-*`, home `/HOME`); `results.json` records raw and sanitized SHA-256.
