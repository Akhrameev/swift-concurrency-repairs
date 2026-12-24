# Contributing

## Report a correction

Open an issue with the affected report section or JSON field, the claim being corrected, a permalink to upstream source (full commit SHA when possible), and the proposed wording. Distinguish observed execution, upstream reporter evidence, source interpretation and unknowns. Include commands, compiler/runtime versions, flags, controls and logs for execution claims. Do not include secrets or machine-specific private paths; retain hashes and document redactions.

## Propose a case

Describe the required lifecycle property, faulty and repaired revisions, a valid ordering, control outcomes and evidence limits. Record upstream PR status and the check date. Disclose whether a report author wrote the proposed fix. A passing test is bounded evidence, not universal correctness or a production failure rate.

**New cases found outside the documented sampling procedure belong in `data/illustrative-cases.json`, never the 29-family `data/case-ledger.json`.** Mark them outside the denominator and do not fold them into existing cohort/handoff counts. A future resampling study requires a separately documented method and denominator.

## Edit and validate the report

`report/report-content.json` is the canonical report content. Export the Markdown edition with `python3 report/export_markdown.py`, then render the PDF with `python3 report/render_report.py` (requires ReportLab). Render and visually inspect every PDF page, check source links/SHAs, verify JSON and manifest hashes, and list unresolved `PENDING_*` / `VERIFY` items in the PR. Do not replace historical logs with new results; give reruns their own provenance.

Preserve `report/swift-concurrency-repairs-v1.0.pdf` byte for byte and leave `v1.0.0` untouched. Release publication, tags and archival uploads are separate maintainer steps after review.

## Release gate

Install `pypdf` as well as ReportLab in the chosen Python environment. Run `python3 tools/validate_artifacts.py` before tagging or publishing. It exits nonzero if a concrete `PENDING_` placeholder remains anywhere in the companion, including commented citation fields and extracted PDF text. An unreadable PDF also blocks release. It requires the report's `release_stage` and publication `status` to be `released`, and rejects preparation labels in the exported Markdown or current PDF.

For draft work only, `python3 tools/validate_artifacts.py --allow-pending` checks integrity and reports all release blockers. This bypass is not a release approval.

Once the authors resolve the placeholders and approve release, set `release_stage` in `report/report-content.json` to `released` and publication `status` to `released`; update the other draft metadata as appropriate. Re-export Markdown and re-render the PDF: the version line and footer then omit the preparation qualifier automatically. Inspect every page, refresh `MANIFEST.json` with `python3 tools/update_manifest.py`, and run the default validator without the draft bypass. Keep the PR body outside the repository.

Contributor evidence used before its PR is merged must be pinned to an immutable head and audited. The release gate also checks the required-file inventory in `data/contributor-artifact-audit.json`; missing or changed evidence blocks release. After integration regenerate the combined manifest. Intentional changes to supplied evidence or documentation require an updated audit, rather than silently weakening the dependency check.

For future replays, commit summaries, results.json, hashes and sanitized logs only when under about 500 KB per run. Put larger raw logs in GitHub Release assets and record each asset’s SHA-256 in hashes.json. Existing evidence is not moved by this policy.

The placeholder gate allows the executor-default literal only in the two archived scouting-batch1 replay runners at the exact paths and SHA-256 values pinned in tools/release_checks.py. Any byte change denies the exemption, and identical content at another path remains blocked. This does not exempt report metadata or other tokens. Preserve the archived runners unchanged.
