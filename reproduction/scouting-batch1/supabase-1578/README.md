# supabase/supabase-swift #1578: a stale subscribe resumes into its replacement's state (candidate I05)

Status: reproduced. Outside the targeted sample and the 29-family denominator. Scouting candidate S02, theme d (actor reentrancy / post-await state).

## The case

[supabase/supabase-swift #1578](https://github.com/supabase/supabase-swift/pull/1578), repair `79e5cd07af6af15296b2dd4400cd9eef00b442d5`, first parent `ce2f5c89b724f2f96ccd316c6517c59b29a5e693`, merged 2026-10-20. Fix author Ranbir Singh (@AndroidPoet), co-authored by Guilherme Souza. Neither report author had a role in it.

`RealtimeChannel` is an actor. A subscribe attempt suspends (connecting the socket, looking up the access token). While it is suspended, a reset or a server close cancels it and a newer subscribe starts and joins. On the parent, when the old attempt resumes it is still allowed to act on the channel: it writes its own `joinRef` and sends a second `phx_join`, and its failure path sees `.subscribing` and resets the channel to `.unsubscribed`, although that state now belongs to the newer attempt. The server-close marker is a single shared flag, so a newer attempt can clear it and the old caller gets a bare `CancellationError` instead of `channelClosedByServer`. The repair records which task a server close cancelled, only cleans up state that still belongs to the failing task, and checks cancellation after the awaited lookups before writing `joinRef`.

Actor isolation makes each step atomic. It does not make the assumption "I am still the current attempt" survive a suspension.

## Result

Upstream tests added by the fix, run with `swift test --skip-build --filter <name>`, 5 runs per revision. Executed by hand by Ehsan Azish on 24 December 2026, Mac13,1 (M1 Max), macOS 27.3, Xcode 27.3, Swift 6.4.4 (`logs/environment.txt`).

| Test | Faulty parent `ce2f5c89` | Repair `79e5cd07` |
| --- | --- | --- |
| `staleSubscribeFailureLeavesReplacementSubscribeUntouched` | failed 5/5: channel no longer `.subscribing` (line 285) | passed 5/5 |
| `serverCloseDuringStaleSubscribeStillSurfacesTypedError` | failed 5/5: `CancellationError` instead of `RealtimeError`; kind not `channelClosedByServer`; channel no longer `.subscribing` (lines 315, 316, 318) | passed 5/5 |
| `cancelledStaleSubscribeNeverJoinsAfterReconnect` | failed 5/5: more than one `phx_join` sent; `joinRef` not the replacement's; channel no longer `.subscribing` (lines 355, 356, 357) | passed 5/5 |

Every faulty run failed at the same expectations. Test bodies took 0.015–0.03 s; the 5 s wall time per run is test-binary launch.

## Limits

- Faulty tree = parent sources unchanged + the repair's `RealtimeChannelSubscriptionTests.swift` (SHA-256 recorded in `results.json`, equal to the upstream blob). That is the only file under `Tests/RealtimeTests` that differs between parent and repair; its new `Gate` and harness hooks use the `accessToken` option and `wsTransport` closure that already exist on the parent.
- The test parks on the first access-token lookup. On the parent that lookup happens inside `performJoin`, after `joinRef` is written; the repair moved it ahead of a cancellation check. So the gate parks at a different point on the parent. That move is part of the fix.
- Deterministic test harness (in-memory socket, test clock, explicit gate), not a production socket or a measured rate.
- Upstream `Package.resolved` was out of date at both revisions, so the pinned build was refused and SwiftPM resolved dependencies fresh. Both revisions resolved to identical dependency versions (`logs/*-build.log`).
- Not run on upstream main: the three test names do not exist on main `f8dc2936` (2026-12-24).

## Reproduce

`reproduction/scouting-batch1/runner/replay.py --root <scratch> --cases supabase-1578` (see `../README.md`).
