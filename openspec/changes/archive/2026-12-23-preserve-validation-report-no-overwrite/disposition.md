# Disposition: Delivered race fix and baselined; input-alias gap open

On 2026-12-23 (UTC), [PR #799](https://github.com/wa-pis/agent-paranoid-android/pull/799)
was delivered as signed merge `1f1d71a6787568f128a09c00fc0b79f6ab8f3f77`.
Its tree matches the independently reviewed head
`94a003f6e518604905395f3281f0cf02a57ac120`, which had 51 successful checks
and five expected skips. All five push workflows on the exact merge passed,
with 51 successful checks and four expected skips. A fresh fetch at archival
confirmed the same main commit and successful checks.

The `artifact-contract` baseline now contains **Validation Report Publication
Retains Explicit Overwrite Permission** and all five scenarios. Ordinary and
scalable local validation pass the same explicit overwrite choice to destination
preflight and atomic report publication. Without authorization, a competing
report remains unchanged, including its identity, even at the final installation
race. Explicit overwrite, the original report budget, sanitized errors and
identity-aware deadline rollback retain their existing contracts. The 36 CLI
regressions cover all three race phases and both overwrite choices across CSV,
JSON and Parquet under both validation policies.

Those regressions use a report destination outside the input bundle and
distinct from every input file. Their input-immutability evidence is limited
to that arrangement. A separate investigation and independent technical
archive review both confirmed a pre-existing input/output alias defect on
the exact merge above, using fictional generated bundles. With `--overwrite`,
pointing the report output at either the input specification or an input data
file returned success and replaced that input with the report. This is a
confirmed open implementation gap against the requirement that input artifacts
remain unchanged. The manifest retains the source identity and safe compact
reproduction evidence. It requires a separate fix and regression coverage;
archival does not claim universal compliance with the input-immutability norm.

All five original files remain byte for byte, including the historical open
delivery task and local checkpoint statements. This disposition closes #799's
bounded overwrite-policy/race delivery and baseline reconciliation task without
rewriting its history or closing the confirmed input-alias implementation gap.
The [archive evidence](../../../../docs/development/evidence/2027-validation-report-no-overwrite-archive.json)
records source hashes, exact-head review, merged checks and baseline coverage.
Other active changes and external evidence gaps remain open. This archive
changes no runtime, source access, dependency, activation, version or release.
