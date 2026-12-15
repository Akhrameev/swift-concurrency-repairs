# Reviewer rerun of the v1.0 replays (plain and TSan)

Run by Pavel Akhrameev in his own terminal, 14 December 2026 (UTC), with `reproduction/second-author-rerun/rerun.sh`, once plain (`replays/`) and once with `TSAN=1` (`replays-tsan/`), each in a new scratch directory. One run per label.

| Label | Plain | TSan (reports / `__tsan` symbols) |
|---|---|---|
| Nuke faulty `be75e5ff` | 40 issues | 40 issues, 0 / 20 |
| Nuke repair `47bc9062` | 0 | 0, 0 / 20 |
| Kingfisher faulty `fcf02a9a` (default, complete) | 100, 100 | 100, 100, 0 / 20 |
| Kingfisher repair `77173fa0` (default, complete) | 0, 0 | 0, 0, 0 / 20 |
| NIO `5bf841dd` / `d2feeaa3` | 2 tests, 0 failures each | 2 tests, 0 failures each, 0 / 63 |

All outcomes equal the AI-executed host and VM runs. NIO #3453 is not reproduced here either (both revisions pass).

`summary.txt` files are exactly as the script printed them at the time. NIO `summary.txt` lines have no test counts; see `results.json`. The logs themselves were not changed beyond sanitizing.

Environment: macOS 26.6.2 arm64, Apple Swift 6.4.2, Xcode 27.2 (`*/logs/environment.txt`). Logs are sanitized (scratch root `/RESEARCH_ROOT`, source clones `/RESEARCH_ROOT/src-*`, home `/HOME`); `results.json` records raw and sanitized SHA-256.
