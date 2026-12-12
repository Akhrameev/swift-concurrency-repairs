# v1.1 commit-specific validation

These checks were executed by Codex during v1.1 preparation on Ehsan's machine on 12 December 2026. They are **not** Pavel Akhrameev's independent rerun or TSan artifacts. No sanitizer was enabled, and NIO or the original Nuke #916 pair was not rerun here.

`results.json` records exact commands, source SHAs, outcomes, environment and hashes. The repaired revisions passed. On the Kingfisher parent, the forced early-cancellation test failed while both controls passed. On the Nuke parent, the unchanged upstream gated regression test failed in both queue modes. Counts are in report Appendix C, not production rate estimates.

## Repeat in disposable checkouts

Use a unique external scratch root, with clones named `nuke` and `kingfisher`. All commands below assume this folder is the current working directory; set `REPRO_CHECK_ROOT` to the absolute scratch root. Keep SwiftPM `--scratch-path` and `--cache-path` explicit. The result metadata uses `/RESEARCH_ROOT` as the redacted root.

For Nuke:

1. Check out `08e6441bb1a79393508760b6e683d12688c27132` and apply `nuke-fixed-adapter.patch` using `git -C "$REPRO_CHECK_ROOT/nuke" apply "$PWD/nuke-fixed-adapter.patch"`.
2. Run `swift test --disable-sandbox --package-path "$REPRO_CHECK_ROOT/nuke" --scratch-path "$REPRO_CHECK_ROOT/build-nuke" --cache-path "$REPRO_CHECK_ROOT/swift-cache" --filter cancellationDuringWillLoadDataPreventsDataLoading --jobs 4`.
3. In another clean disposable checkout, check out parent `2197bea6147a317c7719be439c194783fa45d822`, apply `nuke-parent-adapter.patch`, and use the same command with its package/build paths. The parent patch backports the unchanged fixed upstream test and AsyncGate helper.

Only tests and the manifest are adapted: resource lookup uses `Bundle.module`, and package-local helper conformances omit `@retroactive` for Swift 6.4. Production sources are unchanged. Upstream helper/test code remains under the [Nuke license](../../THIRD_PARTY_LICENSES/nuke-LICENSE).

For Kingfisher:

1. Check out `b9ab44839a00e22366b1a60de42e97d059961cd2`, apply `kingfisher-fixed-adapter.patch`, create `ResearchRepro/`, and copy `kingfisher-actor-fixture.swift` there as `ResearchRepro.swift`.
2. Run `swift test --disable-sandbox --package-path "$REPRO_CHECK_ROOT/kingfisher" --scratch-path "$REPRO_CHECK_ROOT/build-kingfisher" --cache-path "$REPRO_CHECK_ROOT/swift-cache" --filter ResearchRepro --jobs 4`.
3. In another clean disposable checkout, check out parent `b9b2f12289da817b1548de921a38ad43a33b8973`, apply `kingfisher-parent-adapter.patch`, and install the same fixture. Run the same command with its package/build paths, appending `-Xswiftc -DREPRO_FAULTY` to select the original cancellation action.

The Kingfisher fixture differs from the original only by awaiting actor calls. Production source is unchanged. These tests observe cancellation forwarding to a local Swift Task; they do not run full manager/view/URLSession integration. Upstream code remains under the [Kingfisher license](../../THIRD_PARTY_LICENSES/kingfisher-LICENSE).

## Initial setup failures and limitations

`nuke-fixed.log` is a compile failure from the initial test helper's package-local `@retroactive` attributes. `kingfisher-latch.log` is a compile failure from a missing `await` in the test adapter. Successful retries are `nuke-fixed-retry.log` and `kingfisher-latch-retry.log`. Parent logs contain expected assertion failures, not setup failures. Build warnings remain in the logs. The full upstream suites were not run.

The logs replace only the scratch root and home path; hashes of raw and sanitized bytes are distinct and recorded. Whole-command start/end timestamps were not captured, so only build/test durations in logs are available. These finite, forced orderings establish bounded regression outcomes and do not replace the pending second-author replay/mutation evidence.
