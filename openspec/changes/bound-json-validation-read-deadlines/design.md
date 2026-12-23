## Decision

Use the `LocalProfileBudget` already created by `load_dataset_rows` across
all files. Its checks consult any captured MCP request deadline first.
Check before and after the existing size-limited UTF-8 read. Pass the
same deadline check into the structural depth scan and row inspection.

Scan JSON text in bounded character blocks when a deadline applies,
keeping quote, escape and depth state across the blocks. Check before
and after `json.loads`; keep the same decoder and depth limit. Check
after decoding even if the top-level value is not a row array.

Inspect nested values using a stack of iterators. Visit rows, row values
and container children in the previous reverse order, without building
a stack of every row value at once. This preserves existing limit
diagnostic order and scalar cell accounting. Check the original deadline
before admitting the inspected rows.

## Limits

These are cooperative checks. The size-limited text read and native
decoder can finish their current call before the next checkpoint. No
new deadline, parser, counter, output schema or overwrite rule is added.
