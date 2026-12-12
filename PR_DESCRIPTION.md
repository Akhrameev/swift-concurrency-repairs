# PR title

Prepare report v1.1: correct lifecycle claims and add Pavel Akhrameev as co-author

# PR description

## Summary

Prepare v1.1 of *What Swift Concurrency Repairs Actually Guarantee*, incorporating corrections credited to Pavel Akhrameev. Add him as co-author and maintainer, add CODEOWNERS and contribution guidance, and distinguish the authors' human responsibilities from AI-assisted fixture construction, coding and writing. The 29-family labels remain single-author AI-assisted first-pass coding; independent replay validation is not blind second coding.

- Replace the no-local-TSan claim with attributed reports of zero reports on sequential reruns, explain why that result is uninformative about concurrent schedules, and add an early section contrasting the reported lock-removal and latch-removal mutations. Exact second-author experiment artifacts remain pending and are not presented as verified execution.
- Correct Kingfisher #2526 to identify the remembered-cancellation latch. Verify actor-retaining `b9ab44839a00e22366b1a60de42e97d059961cd2` and its parent, and save a new paired component check.
- Correct P30 / Kingfisher #2497: there is no post-background-decode check; cancellation during decode can waste work and leave a memory-cache entry. The view identity guard prevents stale display. Recode the ledger and appendix, and remove P30 as support for the post-use review-checklist row.
- Lead with controls/matched repaired results, remove abstract repetition counts, and explain that fixture ordering is constructed and deterministic rather than a production failure rate.
- Add verified Nuke `08e6441bb1a79393508760b6e683d12688c27132`, quote its pre/post-await checks and describe its upstream gated regression test. Keep it, Embrace #905 / #904 and pending other Embrace leads outside the 29-family sample and denominator.
- Record Embrace #905 as open and unmerged, checked again during the final build on 12 December 2026: fix proposed, pending maintainer review. Disclose that its fix author is a report co-author; this is a GCD/lock check-then-act case, not async/await.
- Add the attributed independent reruns of all three original replays with unchanged outcomes; NIO #3453 remains disputed. Their artifacts remain pending, separate from the new agent-executed commit checks.
- Update v1.1 metadata, regenerate Markdown and PDF from canonical JSON, add a changelog and artifact/source verification records, and refresh the manifest.

The `v1.0.0` tag and v1.0 PDF remain untouched. Historical fixtures and logs retain their original bytes. No merge, new tag, Zenodo upload, arXiv submission or Swift Forums post was performed.

## Validation

New checks were executed by Codex during v1.1 preparation, **not** as Pavel's independent reruns:

| Paired check | Parent | Repair |
| --- | --- | --- |
| Kingfisher cancellation before attachment | 100/100 failures | 0/100 failures |
| Kingfisher cancellation after attachment control | 100/100 pass | 100/100 pass |
| Kingfisher no-cancellation control | 100/100 pass | 100/100 pass |
| Nuke upstream test, queue enabled | Fail | Pass |
| Nuke upstream test, queue bypassed | Fail | Pass |

Kingfisher uses the original fixture with awaited actor calls. Nuke uses the unchanged upstream test, backported to the parent, with test-only manifest/resource/helper compatibility adapters. No production source was modified. These orderings are forced, bounded checks; no sanitizer or full upstream suite was run. Initial test-adapter compile failures are retained separately from successful retries and expected parent assertion failures.

Artifacts: `reproduction/v1.1-validation/` contains commands, complete revision SHAs, environment, sanitized logs, test-only diffs and raw/sanitized hashes. The environment was macOS 27.2.1 (26B131), arm64, Swift 6.4.2, Xcode 27.2 (27B52), SDK 27.2.

All report GitHub source links, sampled PRs and revision pairs were checked for existence. Eight non-GitHub links resolved directly; one academic PDF had a local certificate-chain failure but was readable through the web tool. See the source-verification JSON files.

The Markdown export, JSON, 29-family boundary, triage aggregates, v1.0 PDF hash and complete companion manifest were checked. The v1.1 PDF was rendered and every page visually inspected.

## Full list of remaining placeholders

- `PENDING_AKHRAMEEV_AFFILIATION`: author affiliation in the byline, citation and maintainer record.
- `PENDING_AKHRAMEEV_ORCID`: optional ORCID, commented out in `CITATION.cff`; supply a verified value or remove the unused comment before release.
- `PENDING_AKHRAMEEV_CONFIRMATION`: Pavel's confirmation of the CRediT roles and contribution wording.
- `PENDING_TSAN_ARTIFACTS`: exact counts, commands, environment, copy provenance, mutation diffs, controls and logs for Pavel's TSan replays and concurrent component-copy mutations.
- `PENDING_INDEPENDENT_REPLAY_ARTIFACTS`: Pavel's commands, environments and logs for Nuke #916, Kingfisher #2526 and disputed NIO #3453.
- `PENDING_EMBRACE_LINKS`: exact sources for cancel racing completion and the deadlock-fix/new-gap leads; currently unverified leads, not findings.

Pavel's name was provided by Ehsan. The two commit-specific validation placeholders have been resolved with local paired results; those results do not resolve the pending second-author replay/TSan artifacts.

## Anything not verified

- Pavel's independent replay and TSan outcomes are attributed reports without the requested supporting artifacts; exact mutation numbers and execution details cannot yet be verified.
- The other Embrace lifecycle leads lack exact links and source validation.
- Pavel's affiliation, optional ORCID and contribution confirmation are outstanding.
- Direct TLS verification failed for `https://mbagherz.bitbucket.io/lab-correct-software/papers/akka-actor-bugs.pdf` with a self-signed-certificate error. The web tool could read the same 32-page PDF; the local certificate-chain issue remains documented.
- Embrace #905 remains an unaccepted proposal at the recorded date. Production frequency, duplicate network delivery and universal correctness are not established.

## Manual steps for Ehsan

- [ ] Open this PR from `v1.1` into `main` and request review from **@Akhrameev**. No PR or review request was created by the agent, per Ehsan's instruction.
- [ ] Resolve the placeholders above with Pavel, add the missing artifacts, re-render and review the final PDF, recheck mutable upstream status, then refresh/validate the manifest.
- [ ] Complete review and merge when ready; the agent has not merged this work.
- [ ] After merge, tag **v1.1.0** without moving **v1.0.0**.
- [ ] Create a **Zenodo new version under the existing concept DOI** and add Pavel as a creator alongside Ehsan. Confirm the concept DOI rather than reusing v1.0's version DOI as a new v1.1 identifier; update metadata only with the assigned v1.1 DOI.
- [ ] Post the Swift Forums update with links to the reviewed v1.1 report and archive.

No arXiv publication is part of this preparation.
