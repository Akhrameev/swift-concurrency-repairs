# Contributing

## Report a correction

Open an issue with the affected report section or JSON field, the claim being corrected, a permalink to upstream source (full commit SHA when possible), and the proposed wording. Distinguish observed execution, upstream reporter evidence, source interpretation and unknowns. Include commands, compiler/runtime versions, flags, controls and logs for execution claims. Do not include secrets or machine-specific private paths; retain hashes and document redactions.

## Propose a case

Describe the required lifecycle property, faulty and repaired revisions, a valid ordering, control outcomes and evidence limits. Record upstream PR status and the check date. Disclose whether a report author wrote the proposed fix. A passing test is bounded evidence, not universal correctness or a production failure rate.

**New cases found outside the documented sampling procedure belong in `data/illustrative-cases.json`, never the 29-family `data/case-ledger.json`.** Mark them outside the denominator and do not fold them into existing cohort/handoff counts. A future resampling study requires a separately documented method and denominator.

## Edit and validate the report

`report/report-content.json` is the canonical report content. Export the Markdown edition with `python3 report/export_markdown.py`, then render the PDF with `python3 report/render_report.py` (requires ReportLab). Render and visually inspect every PDF page, check source links/SHAs, verify JSON and manifest hashes, and list unresolved `PENDING_*` / `VERIFY` items in the PR. Do not replace historical logs with new results; give reruns their own provenance.

Preserve `report/swift-concurrency-repairs-v1.0.pdf` byte for byte and leave `v1.0.0` untouched. Release publication, tags and archival uploads are separate maintainer steps after review.
