# Reviewer rerun of supabase-swift #1578 (candidate I05)

Run by Pavel Akhrameev in his own terminal, 24 December 2026 (UTC), with `reproduction/scouting-batch1/runner/replay.py` against a new scratch root. Same revisions, overlay and test filters as Ehsan's run; `--executor "Pavel Akhrameev, by hand"`.

| Test | Faulty `ce2f5c89` | Repair `79e5cd07` | Ehsan's run |
| --- | --- | --- | --- |
| `stale-failure-leaves-replacement` | failed 5/5, line 285 | passed 5/5 | failed 5/5, line 285; passed 5/5 |
| `server-close-typed-error` | failed 5/5, lines 315/316/318 | passed 5/5 | failed 5/5, same lines; passed 5/5 |
| `cancelled-stale-never-joins` | failed 5/5, lines 355/356/357 | passed 5/5 | failed 5/5, same lines; passed 5/5 |

Every faulty failure is at the same expectation lines as Ehsan's run (`results.json`: `issue_lines`), word-for-word identical assertion text. Wall times here (faulty 3.5–12.6 s, repair 3.9–17.9 s) are close to Ehsan's (faulty 5.0–12.0 s, repair 4.8–12.0 s); the first run of each revision is slower in both (first-call `swift test` overhead). Not run on upstream main, same as Ehsan's run: the three test names do not exist there. Environment: `logs/environment.txt` (MacBookPro18,2, M1 Max, macOS 26.6.2, Xcode 27.2, Swift 6.4.2 — Ehsan's run used Mac13,1, M1 Max, macOS 27.3, Xcode 27.3, Swift 6.4.4).

This independent rerun was preceded by an AI-executed rerun (Claude Code at Pavel Akhrameev's direction, same machine, same outcomes and failure lines); only this hand rerun is committed here.

Files: `results.json`, `summary.txt`, `logs/` (sanitized the same way as the parent folder; `hashes.json` records raw and sanitized SHA-256).
