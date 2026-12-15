# Embrace Apple SDK attribution

The illustrative Embrace cases and contributor probes refer to `embrace-io/embrace-apple-sdk`, published by Embrace under Apache-2.0. Upstream source, test APIs, upstream test code copied by the reproduction scripts, quotations and upstream portions of logs retain their original copyright and terms. No ownership of upstream source or maintainer endorsement is claimed.

Preserved upstream material:

- [embrace-LICENSE.txt](embrace-LICENSE.txt), copied from [LICENSE.txt at 3cb9067d141156d2fec61881715950f1c64323c5](https://github.com/embrace-io/embrace-apple-sdk/blob/3cb9067d141156d2fec61881715950f1c64323c5/LICENSE.txt). The same licence blob was checked at the #450 repair and #905 head.
- [embrace-NOTICE.md](embrace-NOTICE.md), copied from [NOTICE.md at db260368339208a0dc57d28d5e24412043f2d2f2](https://github.com/embrace-io/embrace-apple-sdk/blob/db260368339208a0dc57d28d5e24412043f2d2f2/NOTICE.md). This preserves the upstream dependency acknowledgements; it does not assert that all listed dependencies are redistributed here. No root NOTICE was present in the inspected #450 and #632 repair trees.

The contributor's `reproduction/embrace-lifecycle/` scripts and probes are supplied in [report-repository PR #2](https://github.com/EhsanAzish80/swift-concurrency-repairs/pull/2), reviewed at `d7eea65959f9f8a8a43e941ae95f0ea7fbac3ae7`. That PR is a dependency of v1.1 and has not been merged by this preparation. Its #632 runner copies the pinned upstream `EmbraceUploadOperationTests.swift` into disposable source trees; preserve that file's original header and licence when reproducing. The SDK itself is fetched separately rather than vendored in this companion.

The new concurrent probes are identified in their headers as contributor probes, not upstream files. Initial scripts/probes were AI-assisted at Pavel Akhrameev's direction; Pavel supplied separate manual reruns. This note supplies the location requested in his README; after integrating PR #2, replace its temporary **[Ehsan]** licence question with a link to this note.
