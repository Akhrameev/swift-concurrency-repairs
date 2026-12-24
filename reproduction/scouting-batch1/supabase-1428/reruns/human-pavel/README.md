# Reviewer rerun of supabase/supabase-swift #1428 (negative result, not an illustrative case)

Run by Pavel Akhrameev in his own terminal, 24 December 2026 (UTC), with `reproduction/scouting-batch1/runner/replay.py` against a new scratch root. Same revisions, overlay and patch as Ehsan's run; `--executor "Pavel Akhrameev, by hand"`.

| Revision | Result | Failing expectation |
| --- | --- | --- |
| Faulty parent `ede22108` | failed 5/5, 3.0–11.9 s | line 81 only, every run (`AuthClientTests.swift:81:27`) |
| Repair `eca66a26` | passed 5/5, 3.0–8.8 s | none |

Same outcome and the same failing line as Ehsan's run: the parent fails on the first expectation (listener registered synchronously), not the second (leak check), so this rerun confirms the test does not demonstrate the leak — consistent with the case folder's own README and its "not reproduced" status. This case is a negative result and is not going into the report; it was rerun anyway for completeness alongside I05 and I06.

This independent rerun was preceded by an AI-executed rerun (Claude Code at Pavel Akhrameev's direction, same machine, same outcome and failing line); only this hand rerun is committed here.

Environment: `logs/environment.txt` (MacBookPro18,2, M1 Max, macOS 26.6.2, Xcode 27.2, Swift 6.4.2 — Ehsan's run used Mac13,1, M1 Max, macOS 27.3, Xcode 27.3, Swift 6.4.4).

Files: `results.json`, `summary.txt`, `logs/` (sanitized the same way as the parent folder; `hashes.json` records raw and sanitized SHA-256).
