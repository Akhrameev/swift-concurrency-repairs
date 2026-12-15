# What Swift Concurrency Repairs Actually Guarantee

Practitioner technical report by Ehsan Azish and Pavel Akhrameev. Version 1.1, review preparation, 12 December 2026. Two completed local regression comparisons and a targeted source review of 29 production defect families. Not peer reviewed; classifications are provisional AI-assisted first-pass coding without independent human agreement scores.

[Read the report (PDF)](report/swift-concurrency-repairs-v1.1.pdf) | [Download the PDF](https://raw.githubusercontent.com/EhsanAzish80/swift-concurrency-repairs/v1.1/report/swift-concurrency-repairs-v1.1.pdf)

[Read the v1.0 HTML edition on 3nsofts](https://3nsofts.com/insights/swift-concurrency-repair-guarantees). The page, PDF and artifact ZIP were verified to return HTTP 200 on 6 November 2026.

[Archived v1.0 report and artifacts on Zenodo](https://doi.org/10.5281/zenodo.24005436) | [Swift Forums discussion](https://forums.swift.org/t/pitch-split-continuation/90096/15)

v1.1 is a review preparation, with an outstanding contributor-evidence integration dependency; no v1.1 DOI or publication is claimed. The [v1.0 PDF](report/swift-concurrency-repairs-v1.0.pdf) and `v1.0.0` tag are preserved. See [CHANGELOG.md](CHANGELOG.md), [MAINTAINERS.md](MAINTAINERS.md) and [CONTRIBUTING.md](CONTRIBUTING.md). The Zenodo v1.0 archive preserves the initial files, whose README and publication metadata predate the live-link correction; use the links above for current access. The report, original data and logs are licensed under [CC BY 4.0](LICENSES/CC-BY-4.0.txt); original scripts and research fixtures are [MIT licensed](LICENSES/MIT.txt). See [LICENSE](LICENSE) for exact scopes and third-party exceptions.

## Results and scope

- Matched repaired revisions and Kingfisher cancellation-after-attachment/no-cancellation controls passed the selected fixtures. The cancellation-before-attachment failure is a constructed deterministic ordering, not a production rate; exact counts remain in the report tables.
- Kingfisher's operative change is remembered cancellation. Intermediate `b9ab4483` retains the actor and adds the latch; its fixture passes while its parent fails in the new [paired validation](reproduction/v1.1-validation/README.md), distinct from the original lock-based comparison.
- Nuke #916 validates the immediate-subscription/memory-cache path under Swift 6; late-subscriber replay is a separate contract check.
- NIO #3453 remains disputed and excluded from the 29-family denominator.
- Pavel supplied replay, sequential TSan, concurrent component-copy mutation and Embrace probe artifacts in [PR #2](https://github.com/EhsanAzish80/swift-concurrency-repairs/pull/2). Claude Code wrote/executed the initial scripts at his direction; he reviewed and reran them in his own terminal. An [artifact audit](data/contributor-artifact-audit.json) checks sanitized hashes, metadata and counters; it is not a fresh execution. The host and clean VM record macOS 26.6.2, rather than the original macOS 27.2 record. Sequential TSan silence remains uninformative about concurrent schedules.
- P30 concerns wasted decode/cache entries, with no post-background-decode check; it does not establish stale image display.
- Nuke reentrancy and Embrace lifecycle examples are [illustrative cases](data/illustrative-cases.json) outside the targeted sample and the 29-family denominator.

The fixes passed bounded fixtures; no claim covers every schedule. The targeted corpus is not prevalence data. No implemented split-continuation comparison or executed 29-family tool benchmark is claimed. `data/detection-triage.json` separates attributed observations, reporter evidence, predictions and unknowns.

## Contributor evidence dependency

This v1.1 preparation incorporates findings from the immutable [PR #2 snapshot](https://github.com/Akhrameev/swift-concurrency-repairs/tree/d7eea65959f9f8a8a43e941ae95f0ea7fbac3ae7/reproduction). PR #2 targets `v1.1`; PR #1 targets `main`. **PR #2 has not been merged by this preparation.** Its evidence must be reviewed and integrated before PR #1 can be released. The release gate checks all 205 required artifact paths and their reviewed hashes. The existing local mutation-placeholder README is replaced by PR #2, so its old placeholders remain a blocker until integration.

Pavel confirmed his affiliation as Independent developer and ORCID https://orcid.org/0009-0008-2327-3323 in PR #2. After integrating the contribution, regenerate the combined manifest rather than accepting either branch's old manifest unchanged. See [the integration plan](Docs/v1.1-artifact-integration.md) and [Embrace attribution](THIRD_PARTY_LICENSES/embrace-attribution.md). A contributor's `tools/validate_artifacts.py passes` statement refers to draft integrity: the default release command must still fail until dependencies, placeholders and preparation status are resolved.

## Files

- `report/`: PDF, editable report content and PDF renderer.
- `data/`: source-case ledger, completed reproduction summary and tool triage with separately attributed reported reruns.
- `reproduction/fixtures/`: original completed research fixtures and manifest snapshots.
- `reproduction/`: fixture installer, bounded runner, manifest diffs, completed run records and sanitized build/test logs.
- `reproduction/log-provenance.json`: raw-log and sanitized-log hashes plus the exact redaction policy. Published log bytes have different hashes from raw local logs by design.
- `THIRD_PARTY_LICENSES/`: notices for the upstream source/manifests. Upstream projects retain their respective licenses; no ownership of upstream code is claimed.

Human roles are detailed in the report: Ehsan owns the method, ledger, source review and original reproductions; Pavel explicitly confirmed CRediT roles Investigation and Validation in PR #2; the earlier proposed broader roles are not treated as confirmed. AI assisted retrieval, first-pass coding, fixture construction and drafting. The 29-family labels remain single-author AI-assisted first-pass coding unless a blind second coding is completed; replay validation is not independent classification. No upstream maintainer endorsement is implied.

## Reproduction instructions (not run during publication)

Use clean, disposable source checkouts named `nio`, `nuke`, and `kingfisher` under one research root. The recorded source pairs are in `reproduction/results.json`; use the parent/repair exactly. The original environment was an M1 Max Mac Studio, 32 GB, macOS 27.2, Swift 6.4.2/Xcode 27.2. This was not a source-era toolchain comparison. Package dependency setup may need network access; the fixtures are offline.

Read `reproduction/install_fixtures.py` before using it; it edits research manifests and adds a test target. Keep unrelated work out of the disposable root. Create `logs` under that root. From `reproduction/`, install one case and invoke the saved runner with `REPRO_ROOT` pointing to the absolute research root. On the faulty Kingfisher parent the test adapter needs `-DREPRO_FAULTY`; an added complete-checking context uses `-strict-concurrency=complete`. Exact commands with placeholder roots are retained in `results.json`.

The runner's 300-second limit is a timeout, not success. Its process exit status is not a reliable summary of test outcome: inspect each generated metadata JSON `exit_code`, `timed_out`, and the test log. Do not infer that a passing shell wrapper means the test passed. Existing historical behavior of the runner is preserved for provenance.

No current Swift test is launched by the report renderer. Original v1.0 logs remain historical evidence. Separate v1.1 commit-specific validation, when completed, is recorded under `reproduction/v1.1-validation/`; second-author artifact execution remains distinct from our local checks.

## Citation and related copies

The report and artifact publication locations are tracked in `publication.json`. The existing Zenodo DOI identifies v1.0 only. A v1.1 archive, co-author creator metadata, tag and Swift Forums update remain manual post-review steps; this PR does not publish them.
