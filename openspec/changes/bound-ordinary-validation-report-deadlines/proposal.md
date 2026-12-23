# Keep the ordinary validation deadline through CLI report publication

## Why

Ordinary standalone `validate --output` passes an invocation
`GenerationBudget` to dataset validation, then publishes the report without
that budget. On exact main `be2ae374cee7a3f179310681f8b07725ec9bddc9`,
fictional CSV, JSON and Parquet bundles reproduce a successful CLI result
and a new or overwritten report after the original deadline expires.

## What changes

- Retain the existing ordinary validation budget and pass the same object
  through report destination preflight and the existing JSON artifact writer.
- Reject expiry after validation, around report serialization and at the
  existing atomic publication checkpoints, using the existing deadline error.
- Preserve timely report bytes, CLI results, filesystem admission,
  overwrite policy and identity-aware rollback.

## Scope

Affected specification: `artifact-contract`. The implementation boundary is
the ordinary branch of the local `validate_dataset_artifacts` helper in
`io/commands.py`; the JSON artifact writer already accepts a deadline budget.

The ordinary input `LocalProfileBudget` remains separate. Create the
validation budget after input reading, as before. CLI without `--output`,
MCP, scalable validation and recovery retain their existing behavior.
No budget reset, new work charge, dependency change or native preemption
is introduced.
