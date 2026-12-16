# Schema deadline enforcement

## Ownership

`validation/schema_validator.py` owns schema traversal. Add a keyword-only
optional `GenerationBudget` there, check at entry/completion and while preparing
entities/fields and traversing unexpected entities, rows, primary keys and cells.
Place checks before early-continue paths so malformed or nullable input cannot
skip the deadline. Reuse prepared type predicates and preserve error order.

Forward exactly the same budget at the three production call sites in
`validation/reconciliation.py` and `io/transformation_batch.py`. This retains
the caller clock and accumulated rule work through public validation, generation
and all existing fictional CSV/Parquet/configured SQL transformation consumers.
The helper may create a default only when its optional argument is absent.

Use `GenerationBudget.check`, not `consume_rule_work` or `iter_rule_work`:
schema validation needs cooperative deadline checks, while the established work
counter charges native and business rules. Do not silently add a new work unit.
Limit failures keep existing sanitized CLI/transport/executor boundaries and
must precede trusted result/publication. No new exception wrapping or source
access is necessary.

## Evidence

First reproduce delayed schema rejection on unchanged code with finite
controlled clocks, then verify immediate next-checkpoint refusal. Cover rows
and wide rows, missing/malformed/null input, primary-key paths, field preparation,
empty input and entry/completion. Verify ample-budget report/error parity,
seeded results, unchanged rule counter and caller data. Exercise the batch
call site independently of per-source validation, and all supported fictional
source labels where final schema validation is shared. Run focused suites,
project gates and independent review before marking local work complete.

## Delivery

This change remains active until merged delivery and remote checks are recorded.
Local tests do not authorize a dataset, live connection, new activation or release.
