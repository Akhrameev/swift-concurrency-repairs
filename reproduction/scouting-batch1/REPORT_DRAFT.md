# Draft report sections for v1.2 (from scouting batch 1)

For promotion into `report/report-content.json` on `v1.2` after Pavel's review. Same structure as I01–I04. Numbering assumes I04 is the last existing case.

---

## I05. supabase-swift #1578: an actor does not keep "I am still the current attempt" across a suspension

`RealtimeChannel` is an actor. A subscribe attempt suspends while it connects and looks up the access token. If a reset or server close cancels it during that suspension and a newer subscribe joins, the old attempt on the parent still acts when it resumes: it writes its own `joinRef`, sends a second `phx_join`, and its failure path resets the channel to `.unsubscribed` even though that state now belongs to the newer attempt. A shared server-close flag that the newer attempt clears also makes the old caller receive a bare `CancellationError` instead of `channelClosedByServer`. The repair (79e5cd07) records which task a server close cancelled, cleans up only state owned by the failing task, and checks cancellation after the awaited lookups before writing `joinRef`. [SB1]

The three upstream tests added by the fix failed on the parent (ce2f5c89) in 5 of 5 runs each, always at the same expectations, and passed on the repair in 5 of 5. Runs were executed by hand on macOS 27.3 with Swift 6.4.4. Only the repair's test file was added to the parent; production source was unchanged. The test parks on the first access-token lookup, which on the parent sits after `joinRef` is written; moving it is part of the fix. The harness is deterministic (in-memory socket, test clock, explicit gate); this is not a production rate.

This is the I01 pattern in an independent project: actor isolation makes each step atomic, but an identity or ownership assumption taken before `await` has to be rechecked after it.

## I06. swift-service-lifecycle #177: a cancelled child must not take its sibling's outcome

`cancelOnGracefulShutdown` runs the caller's operation and a shutdown watcher as children of one throwing task group. On the parent (3a186eae), task cancellation makes the watcher throw `CancellationError` at once, and the group surfaces that error while the operation is still running. The repair (d7fe0e73) has the watcher return a reason instead of throwing and then waits for the operation's own outcome. [SL1]

With the fix's own tests, the parent hung in 5 of 5 runs (killed at 120 s; the test needs about 0.5 s), and in the error test it threw something other than the operation's error in 5 of 5. Both tests passed 5 of 5 on the repair and on upstream main of 24 December 2026. Runs were executed by hand on macOS 27.3 with Swift 6.4.4; only the repair's test file was added to the parent. The hung runs produced no output before being killed, so the logs show that the test did not finish, not where it waited. The 500 ms uncancellable delay makes this a constructed ordering.

The obligation is completion ownership inside structured concurrency: cancellation decides when to stop waiting for shutdown, not whose result the caller receives.

## Negative result (ledger only, not a report case)

supabase-swift #1428 (listener registration deferred to a `Task`): under the upstream test, only the precondition "registered synchronously" failed on the parent. The leak check (count 0 after cancellation) passed in 5 of 5 runs, so the described leak was not demonstrated. Recorded in `data/scouting-candidates.json`.

## References to add

**[SB1]** supabase-swift #1578, repair 79e5cd07af6af15296b2dd4400cd9eef00b442d5. https://github.com/supabase/supabase-swift/pull/1578

**[SL1]** swift-service-lifecycle #177, repair d7fe0e731499a8dcce53bf4cbbc812c8e565d3a7. https://github.com/swift-server/swift-service-lifecycle/pull/177

## Checklist rows that gain support

- "When is work obsolete? Revalidate after suspension points" → add illustrative I05.
- "Who owns completion?" → add illustrative I06.
