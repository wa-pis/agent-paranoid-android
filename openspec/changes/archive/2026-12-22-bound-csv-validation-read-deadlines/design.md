## Decision

Reuse the `LocalProfileBudget` already created by `load_dataset_rows` for
inventory and shared by every file. Its deadline check already consults any
captured MCP deadline first. Keep the existing CSV reader, format detection,
limits and scalar decoder.

Check between encoding detection, opening, sampling, dialect and header
admission. Replace the implicit row loop with checked iterator advancement so
the same check applies after the native parser returns a row or signals
exhaustion. Check after converting the row before admitting it, and before
returning the file's rows to the caller.

## Limits

The checks are cooperative. They cannot interrupt an active filesystem
operation or CSV parser call. A late successful operation cannot introduce rows
or a validation report after the next checkpoint. No new budget, work charges,
response fields or overwrite rules are needed.
