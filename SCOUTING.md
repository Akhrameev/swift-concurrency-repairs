# v1.2 illustrative-case scouting

Scouted 24 December 2026 on `v1.2-scouting`, based on v1.2 (`09f7d46`). These are candidates, not report findings. No replay, build, upstream comment or publication was performed. Main, v1.2 and the released PDFs remain unchanged.

Require a merged fix from 1 January 2024 onward, a Swift repository with at least 500 current stars, and a test added/changed by that fix exercising the bug. Existing ledger/illustrative URLs and SHAs, including nested I03 entries, are excluded. Parent SHAs below are repair-commit parents, not mutable PR base refs. [Structured records](data/scouting-candidates.json) contain full SHAs, pinned test sources, authors, cost estimates and search queries.

Ranking reserves the first five slots for one representative per theme, then favors SwiftPM cost and test clarity. The app case therefore outranks additional library cases despite simulator cost. Low = focused `swift test`; medium = Xcode simulator; high = expected service/device setup. Costs are estimates, not measured timings.

Themes: **a** Swift 6.2 isolation semantics/defaults; **b** continuation misuse; **c** stream termination/buffering or TaskGroup cancellation; **d** actor reentrancy/post-await state; **e** app repositories.

| Rank | Candidate | Theme | Stars | Primary test oracle | Build / cost | Author; report co-author? |
| --- | --- | --- | ---: | --- | --- | --- |
| 1 | [supabase/supabase-swift #1428](https://github.com/supabase/supabase-swift/pull/1428) | c | 1,315 | [`authStateChangesRemovesListenerWhenCancelledBeforeRegistrationRuns`](https://github.com/supabase/supabase-swift/blob/eca66a265c38b97a37e3101f6166d4f019b5e156/Tests/AuthTests/AuthClientTests.swift#L71) | SwiftPM / **low** | @grdsdev; no |
| 2 | [supabase/supabase-swift #1578](https://github.com/supabase/supabase-swift/pull/1578) | d | 1,315 | [`staleSubscribeFailureLeavesReplacementSubscribeUntouched`](https://github.com/supabase/supabase-swift/blob/79e5cd07af6af15296b2dd4400cd9eef00b442d5/Tests/RealtimeTests/RealtimeChannelSubscriptionTests.swift#L265) | SwiftPM / **low** | @AndroidPoet; no |
| 3 | [supabase/supabase-swift #1988](https://github.com/supabase/supabase-swift/pull/1988) | b | 1,315 | [`handshakeThrowsOnceAndCancelsTaskThatOpensAfterFailing`](https://github.com/supabase/supabase-swift/blob/ddb3bfdd477e25c891d24ed1b0b80a61b73d267f/Tests/RealtimeTests/WebSocketTests.swift#L288) | SwiftPM / **low** | @grdsdev; no |
| 4 | [pointfreeco/swift-dependencies #476](https://github.com/pointfreeco/swift-dependencies/pull/476) | a | 2,207 | [`testNonisolatedNonsending`](https://github.com/pointfreeco/swift-dependencies/blob/6172b108e6930c5329fb6081a8f869ed161f7b73/Tests/DependenciesMacrosPluginTests/DependencyEndpointMacroTests.swift#L445) | SwiftPM / **low** | @ibrahimkteish; no |
| 5 | [mozilla-mobile/firefox-ios #33666](https://github.com/mozilla-mobile/firefox-ios/pull/33666) | e | 13,093 | [`test_background_withInFlightTranslation_reloadsForAutoRetranslate`](https://github.com/mozilla-mobile/firefox-ios/blob/d4f374db664ab3ccc95b01317196c34263ed0be1/firefox-ios/firefox-ios-tests/Tests/ClientTests/TranslationsTests/TranslationsMiddlewareTests.swift#L1673) | Xcode / **medium** | @razvanlitianu; no |
| 6 | [swift-server/swift-service-lifecycle #177](https://github.com/swift-server/swift-service-lifecycle/pull/177) | c | 549 | [`testCancelOnGracefulShutdownSurvivesCancellation`](https://github.com/swift-server/swift-service-lifecycle/blob/d7fe0e731499a8dcce53bf4cbbc812c8e565d3a7/Tests/ServiceLifecycleTests/GracefulShutdownTests.swift#L357) | SwiftPM / **low** | @fabianfett; no |
| 7 | [apple/swift-async-algorithms #449](https://github.com/apple/swift-async-algorithms/pull/449) | c | 3,722 | [`readThrowsCancellationWhenTaskStartsCancelled`](https://github.com/apple/swift-async-algorithms/blob/11645b8feb9081ecf0f27b6f4d0821bd550fed01/Tests/AsyncStreamingTests/MultiProducerSingleConsumerChannel/MultiProducerSingleConsumerAsyncChannelTests.swift#L80) | SwiftPM / **low** | @thliu21; no |
| 8 | [Alamofire/Alamofire #3999](https://github.com/Alamofire/Alamofire/pull/3999) | b | 42,394 | [`testThatDataTaskCanBeCancelledConcurrently`](https://github.com/Alamofire/Alamofire/blob/b2d6f41fd37f4cd25e4996f89fc46bb6d2b2857e/Tests/ConcurrencyTests.swift#L45) | SwiftPM / **high** | @jshier; no |

Stars and identities were checked on the scouting date. “No” means neither Ehsan nor Akhrameev was found as PR or repair author, not a claim about every review or alternate identity.

## 1. supabase/supabase-swift #1428: AsyncStream listener cleanup

Parent `ede22108bae44575efe8ab1e8b881a2a80837f89` → repair [`eca66a265c38b97a37e3101f6166d4f019b5e156`](https://github.com/supabase/supabase-swift/commit/eca66a265c38b97a37e3101f6166d4f019b5e156); merged 2026-10-05.

Best first replay for actual AsyncStream termination ownership: the added test asserts both registration and removal counts rather than inferring cleanup from process exit. The production diff moves listener attachment and onTermination out of an unstructured Task, directly targeting the early-cancellation window. SwiftPM and mocked auth avoid a Supabase service. The parent needs the new read-only listener-count hook as test support; preserve its faulty registration order.

## 2. supabase/supabase-swift #1578: Stale subscribe overwrites replacement

Parent `ce2f5c89b724f2f96ccd316c6517c59b29a5e693` → repair [`79e5cd07af6af15296b2dd4400cd9eef00b442d5`](https://github.com/supabase/supabase-swift/commit/79e5cd07af6af15296b2dd4400cd9eef00b442d5); merged 2026-10-20.

This is the strongest new actor-reentrancy story: actor serialization does not prevent an older suspended operation from resuming into a newer operation’s state. The fix checks task identity in catch and cancellation after awaited lookups. Added tests park the old attempt while a replacement starts. The in-memory socket and test clock keep expected replay cost low. Use the merged test names, because the PR description retains an older state-manager name.

## 3. supabase/supabase-swift #1988: WebSocket handshake resumes twice

Parent `c309d0a818cccbbd93231bcf1efa8a46b36b0ae2` → repair [`ddb3bfdd477e25c891d24ed1b0b80a61b73d267f`](https://github.com/supabase/supabase-swift/commit/ddb3bfdd477e25c891d24ed1b0b80a61b73d267f); merged 2026-12-21.

A direct exactly-once checked-continuation case complements I04’s missing completion. Tests deliver callback orders explicitly through an idle URLSession task, so no live server is needed and the repair has concrete assertions. Its main disadvantage is parent portability: Handshake is new in the repair. A test-only adapter must reach the original delegate callbacks without importing the fix. No paired replay outcome is claimed yet.

## 4. pointfreeco/swift-dependencies #476: Lost nonisolated(nonsending) in macro

Parent `2f83b70a6fbf45795dd40ccaa907bad3c8d93fe1` → repair [`6172b108e6930c5329fb6081a8f869ed161f7b73`](https://github.com/pointfreeco/swift-dependencies/commit/6172b108e6930c5329fb6081a8f869ed161f7b73); merged 2026-12-22.

This fills the Swift 6.2 semantics theme without counting a warning cleanup or a Sendable-only patch. The macro dropped the execution-isolation specifier from forwarding methods; three new expansion snapshots directly detect that loss. Keep the claim narrow: code-generation tests do not trace runtime actor scheduling. The canImport guard is a replay trap, and the pinned manifest needs Swift 6.4 even though nonsending originated in 6.2.

## 5. mozilla-mobile/firefox-ios #33666: Backgrounded translation recovery

Parent `21d40e2a5262f37033e61423e4d57e10fad5bf12` → repair [`d4f374db664ab3ccc95b01317196c34263ed0be1`](https://github.com/mozilla-mobile/firefox-ios/commit/d4f374db664ab3ccc95b01317196c34263ed0be1); merged 2026-05-26.

This earns app coverage rather than adding another library-only stream example. The positive regression starts a stalled translation, simulates backgrounding and checks concrete reload/loading actions; another checks foreground recovery. The implementation owns and cancels the translation task and suppresses post-await completion/error publication after cancellation. Expect a simulator build. Inverted-expectation tests are companions, not standalone sufficient oracles, and mocked notifications are not real OS-suspension evidence.

## 6. swift-server/swift-service-lifecycle #177: TaskGroup shutdown loses result/error

Parent `3a186eae18cc7349cc33f5b67a08ad0826136561` → repair [`d7fe0e731499a8dcce53bf4cbbc812c8e565d3a7`](https://github.com/swift-server/swift-service-lifecycle/commit/d7fe0e731499a8dcce53bf4cbbc812c8e565d3a7); merged 2024-02-22.

Adds structured-concurrency coverage after the first theme pass: task-group cancellation must not discard an operation’s eventual result or replace its error with the watcher’s cancellation. Both added tests have clear completion/error outcomes and use a short uncancellable delay. This is a low-cost SwiftPM candidate with a simpler toolchain than the newer streaming package. Bound any later replay externally because a pre-fix hang is an expected possibility.

## 7. apple/swift-async-algorithms #449: Already-cancelled child reaches late reader

Parent `a5195afbd5dd3abab4bb0c67569d718c03030b6b` → repair [`11645b8feb9081ecf0f27b6f4d0821bd550fed01`](https://github.com/apple/swift-async-algorithms/commit/11645b8feb9081ecf0f27b6f4d0821bd550fed01); merged 2026-09-03.

The cancellation ordering is explicit: a child added to an already-cancelled TaskGroup starts cancelled before it installs its read continuation. The new test rejects execution of the read body and requires CancellationError; a control checks normal source completion. This covers TaskGroup-to-reader cancellation rather than another onTermination listener. SwiftPM keeps nominal cost low, but experimental lifetime features and OS requirements need checking before replay.

## 8. Alamofire/Alamofire #3999: Concurrent cancellation duplicates serializer

Parent `7be73f6c2b5cd90e40798b06ebd5da8f9f79cf88` → repair [`b2d6f41fd37f4cd25e4996f89fc46bb6d2b2857e`](https://github.com/Alamofire/Alamofire/commit/b2d6f41fd37f4cd25e4996f89fc46bb6d2b2857e); merged 2026-01-31.

Adds an independent checked-continuation crash caused by callback ownership. The test attaches two async serializers to one request and cancels both concurrently, exercising the serializer queue rather than a newly extracted facade. It ranks last because the oracle is stress-based and the shared endpoint helper defaults to a local HTTP fixture. Service-free execution might work for this path, but has not been tested. This differs from the ledger’s older retry-loop cancellation fix.

## Screening notes and limits

- **No replay results are claimed.** A changed test is a prospective oracle, not evidence of parent failure/repair success here. Commands in the JSON are suggestions only.
- **Theme a is narrow.** #476 detects loss of an execution-isolation specifier, not a warning or Sendable-only cleanup. It does not demonstrate runtime actor scheduling; no qualifying runtime oracle for @concurrent/default MainActor was established.
- **Apps were searched explicitly.** IINA #5259, Signal’s ensure-resume commit and two NetNewsWire refresh/sync commits had no changed tests. Ice Cubes #2422 lists test runs but adds no regression. Manual steps do not fill the app slot.
- **The star cutoff is strict.** swift-concurrency-extras #78 (497) and duckduckgo/apple-browsers #6267 (287) were excluded despite useful tests.
- **Parent adapters are unverified.** Supabase #1988 introduces Handshake; do not copy the production repair into a faulty baseline. Auth #1428 needs an observational hook, and Firefox needs notification-test compatibility work.
- **Broader analogues stay outside the strict eight.** AsyncAlgorithms #387 tests share buffering rather than the requested paths. NIO #3044 has a blocking test with a thread-progress FIXME.
- Report sections, counts, credits, PDFs and publication metadata were not changed. The companion manifest includes these scouting records.
