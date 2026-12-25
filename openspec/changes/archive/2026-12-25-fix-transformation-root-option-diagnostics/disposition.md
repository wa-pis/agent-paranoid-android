# Disposition: Accepted value-free diagnostics and baseline integration

On 2026-12-25 UTC, the six completed tasks were reconciled with PR #806 and
signed RC2 source `aa0691fa998fb79bd0259e88adc72fef10acff44`.
The independent source-B review explicitly covers the diagnostic correction;
the complete candidate composition and artifacts have separate acceptance.
See the [reconciliation report](../../../../docs/development/rc2-openspec-archive-review.md).

Normal archival adds the complete **Value-free malformed root-flag diagnostics**
requirement and all three scenarios to `selective-source-transformation`.
The preceding baseline is an exact byte prefix and the added body occurs once.
All four original files retain their bytes and modes, including the delta.
The [manifest](../../../../docs/development/evidence/2027-rc2-openspec-archive.json)
records those identities.

Malformed leading flags retain fixed, value-free text/JSON errors before any
source, receipt or execution handler; ordinary commands and literal delimiters
retain their established meaning. This integrates accepted behavior only.
It changes no execution registration, approval authority or runtime code.
The archive is prepared locally; stable 1.8.2 remains a separate future decision.
