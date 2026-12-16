# Mandatory privacy traversal deadline

`validate_generated_row_privacy` in `safety.py` owns row-content privacy policy.
It must reuse the caller's `GenerationBudget` when supplied and create one
bounded default only for omitted internal arguments. Add cooperative checks at
entry/completion and within entity, field-policy, row and cell loops, including
null/native-numeric/numeric-text/identifier/DECIMAL continuations. Check failure
returns as well: expiry during a detector cannot return a list or successful
result instead of the existing generation-limit error. Use fixed value-free
stage text and preserve outer sanitized executor/publication boundaries.

Forward exactly the same budget from both `validation/reconciliation.py` sites
and `postgres_sql_export.py`. No new spec-safety/profile/normalization deadline
contract is claimed. No rule-work charge, seed, resource ceiling, classification,
source authority, receipt, activation or public-export signature change.
Sufficient-budget error order, early privacy refusal, policy semantics, caller
inputs and seeded output remain unchanged. Internal two-argument calls and
`parse_numeric_strings` remain compatible. These are cooperative checkpoints,
not hard CPU/RSS preemption.

First freeze public-path failing regressions on unchanged runtime, then add the
minimal implementation. Cover default/caller identity, empty/preparation/final
boundaries, every early-return/continue family, all generation modes and report
settings, SQL rendering/publication, all four fictional transformation source
formats and shared batches. Compare ample-budget results against exact base,
run appropriate full gates and independent review before local completion.
Remote delivery and archival remain separate until merged evidence exists.
