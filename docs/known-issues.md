# Known Issues

## Validation corrections in the current checkout

The cases below were observed in the pre-fix checkout reporting version
`1.5.0`; the installed PyPI wheel was not independently checked. Corrections are
implemented in the current working tree; release verification is pending. This
page does not claim that a new release has been published. Revalidate affected
datasets with the corrected code before relying on earlier validation reports.

| Case in the audited baseline | Current checkout behavior |
| --- | --- |
| CSV boolean/numeric strings could skip conditional-required rules | Validation uses declared field types without changing input rows |
| Formula comparisons could treat different integers above `2**53` as equal | Integer comparison and integer sum/count arithmetic preserve precision |
| A formula consuming an aggregate could fail despite a satisfiable spec | Formula and aggregate calculations follow their dependencies; cycles and conflicting targets fail early |
| Composite JSON primary/foreign keys could raise `TypeError` | Malformed keys produce validation errors without exposing their values |

See [Generation Contract Corrections](reference/generation-contract-migration.md)
for compatibility and remaining solver limits, and the
[validation consistency change](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/validation-consistency-hardening/proposal.md)
for scope. These corrections do not add a general solver for arbitrary
interacting rules.

Resolved security findings and their original risk dispositions are retained in
[Historical Security Findings](security-history.md).
