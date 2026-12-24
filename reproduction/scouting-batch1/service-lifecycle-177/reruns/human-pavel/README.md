# Reviewer rerun of swift-service-lifecycle #177 (candidate I06)

Run by Pavel Akhrameev in his own terminal, 24 December 2026 (UTC), with `reproduction/scouting-batch1/runner/replay.py` against a new scratch root. Same revisions, overlay and test filters as Ehsan's run; `--executor "Pavel Akhrameev, by hand"`.

| Test | Faulty `3a186eae` | Repair `d7fe0e73` | Main `41bfb861` | Ehsan's run |
| --- | --- | --- | --- | --- |
| `survives-cancellation` | timeout 5/5 (120 s each) | passed 5/5, 1.6–1.7 s | passed 5/5, 1.6–2.3 s | timeout 5/5; passed 5/5 (repair and main) |
| `survives-error` | failed 5/5, 1.8–3.1 s, same assertion (line 398, not `MyError`) | passed 5/5, 1.7–1.8 s | passed 5/5, 1.7–1.8 s | failed 5/5 at the same line; passed 5/5 (repair and main) |

Every faulty failure is the same assertion at the same line as Ehsan's run (`results.json`: `issue_lines`). Faulty-run wall times here (2.7–3.1 s) are shorter than Ehsan's (6.9–10.1 s) and repair/main runs are also faster (1.6–1.9 s vs. 2.4–3.4 s); outcomes are identical, only machine speed differs. Environment: `logs/environment.txt` (MacBookPro18,2, M1 Max, macOS 26.6.2, Xcode 27.2, Swift 6.4.2 — Ehsan's run used Mac13,1, M1 Max, macOS 27.3, Xcode 27.3, Swift 6.4.4).

This independent rerun was preceded by an AI-executed rerun (Claude Code at Pavel Akhrameev's direction, same machine, same outcomes and failure lines); only this hand rerun is committed here.

Files: `results.json`, `summary.txt`, `logs/` (sanitized the same way as the parent folder; `hashes.json` records raw and sanitized SHA-256).
