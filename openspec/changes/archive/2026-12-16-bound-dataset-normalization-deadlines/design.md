# Invocation-bound normalization

`validation/values.py:normalize_dataset_values` owns schema-directed scalar
normalization. Its only production callers are public `validate_dataset` and
combined `_validate_generated_dataset` in `validation/reconciliation.py`.
Reports, ordinary workflow/streaming CSV validation and PostgreSQL SQL rendering
reach those callers. Ordinary generation's mandatory validator and registered
transformation synthesis do not normalize; do not infer a new path there.

Accept a keyword-only optional `GenerationBudget`, using the supplied object
unchanged or one bounded default. Reuse fixed `validation normalization` stage
text. Check entry/completion, schema entity/field preparation, supplied entity,
row and cell traversal, including no-conversion/error/unknown-field paths.
Check immediately after nullable/parser processing before row copy/assignment:
expiry in a parser must not cause another normalization allocation first.
Loops replace comprehensions only where a checkpoint is needed and retain
insertion order and last-entry semantics. No rule-work charge/reset.

Existing scalar/parser selection, nullable empty-text conversions, unknown
entities/fields, ordered structural diagnostics and copy-on-write behavior stay
unchanged with sufficient time. Two positional arguments remain compatible;
existing public signatures and serialized contracts do not change. Checkpoints
cannot forcibly interrupt one parser/copy or guarantee CPU/RSS limits.

Execute finite failing regressions before runtime changes, then cover explicit
and default budgets, tall/wide/final-cell expiry, empty/preparation/completion,
malformed containers and all continuation families. Verify exact caller identity
and no native/business work change; use ordinary synthetic CSV/JSON/Parquet
artifacts and actual temporary publication cleanup. Compare ample outputs,
ordered errors and identity/immutability against the frozen carry snapshot.
Full project gates plus a separate author-independent review precede local
completion. Preserve prior verification files as historical source-bound
records, not new evidence for this change. Remote delivery is a separate task.
