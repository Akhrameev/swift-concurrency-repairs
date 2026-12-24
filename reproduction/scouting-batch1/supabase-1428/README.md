# supabase/supabase-swift #1428: listener leak on early cancellation (not reproduced)

Status: the described leak did **not** reproduce under the upstream test. Kept as a negative result. Not an illustrative case. Scouting candidate S01, theme c.

## The case

[supabase/supabase-swift #1428](https://github.com/supabase/supabase-swift/pull/1428), repair `eca66a265c38b97a37e3101f6166d4f019b5e156`, first parent `ede22108bae44575efe8ab1e8b881a2a80837f89`, merged 2026-10-05. Fix author Guilherme Souza. The PR says that `authStateChanges` registered its listener and set `onTermination` inside an unstructured `Task`, so a consumer that cancelled before that task ran would leak the listener. The repair attaches the listener and sets `onTermination` synchronously.

## Result

Upstream test `authStateChangesRemovesListenerWhenCancelledBeforeRegistrationRuns`, 5 runs per revision. Executed by hand by Ehsan Azish on 24 December 2026, Mac13,1 (M1 Max), macOS 27.3, Xcode 27.3, Swift 6.4.4.

| Revision | Result | Failing expectation |
| --- | --- | --- |
| Faulty parent `ede22108` | failed 5/5 | line 81 only: listener count 0, expected 1, right after creating the stream |
| Repair `eca66a26` | passed 5/5 | none |

The test has two expectations. Line 81 checks that the listener is registered synchronously; on the parent it fails by construction, because registration is deferred to a `Task`. Line 90 checks that the count is 0 after the consumer is cancelled; that is the leak check, and it **passed** on the parent in all five runs. So the test shows the timing change, not the leak.

## Limits

- Faulty tree = parent sources + the repair's `AuthClientTests.swift` + the repair's 4-line read-only `listenerCount` accessor (`runner/patches/`, byte-identical to the upstream hunk). No production behaviour changed.
- Under `withMainSerialExecutor` and `Task.megaYield()`, the parent's late registration and its late `onTermination` may both run, and remove the listener, before the second check. This replay does not show whether the leak occurs under other schedules; it only shows that this test does not demonstrate it.
- Not run on upstream main: the test name does not exist on main `f8dc2936`.
