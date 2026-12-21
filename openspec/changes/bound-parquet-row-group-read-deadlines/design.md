# Design: Cooperatively bound Parquet profile reads

Create no new timer. The profiler's existing `LocalProfileBudget` checks both
its local deadline and the captured MCP request deadline, when present. Use it
throughout adapter traversal. Keep the existing timers in the outer MCP
workflow, including the finalization checks delivered by #780.

Keep the 256-row cap. Traverse group indices in file order without
materializing a list of all groups. Check before opening each single-group
iterator (`iter_batches(batch_size=256, row_groups=[index])`). Check again
before every iterator advance, including the call that discovers exhaustion,
and after the native result before inspecting, charging or converting a
batch or moving to the next group. Check after exhaustion and before
accepting completion. An all-groups iterator can yield one batch spanning
several small groups, so checking its `next` alone is insufficient. Disable
explicit Parquet prebuffering for the profiling reader so it does not
prefetch later groups across these boundaries.

Apply the same deadline to the expanded-size metadata walk at the group
and column-chunk boundaries, and to null evidence at the group and stats
boundaries. Check after native work before starting another operation or
accepting a size, null count, or unknown result, including on the last group.
Make deadline propagation to the shared footer size helper optional and
leave callers outside profiling on their existing path. Keep file size,
input cardinality and footer size admission before payload decoding.

Keep accumulated rows, logical cells, decoded bytes, dictionary expansion,
sensitivity and capped distinctness evidence across every batch and group.
Keep the existing accounting formula and ceilings. When native batches
split at group boundaries, actual buffer sizes can change (for example
nullable bitmaps can round separately). Enforce the charge for each actual
batch without reassembling batches or waiving a limit. Compare profile
bytes for inputs admitted by both scans, without promising identical
near-limit admission or elapsed time.

These checks admit the next unit of work cooperatively. They cannot preempt
an Arrow call already running or bound OS read-ahead, native decoder peak
RSS, or time spent inside a native call. Retain the current file opening
and cleanup ownership. Do not change the dataset validation reader, CLI
publication, MCP finalization/transport, or Python inference after the
adapter returns.
