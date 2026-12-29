# Keep the deadline in the local dataset reader

The local reader already creates one `LocalProfileBudget` before inventory and
passes it into SQL parsing. Use the same budget in the Parquet branch.
When the reader is called by MCP `validate_dataset` on a non-scalable
bundle, this budget already captures the active request deadline and
checks it before the local limit. Do not start another timer or add a
public parameter. Reuse the optional
deadline checkpoints in the footer and Arrow batch limit helpers. Check
around file opening, before and after each native iterator advance
(including `StopIteration`), after checking a batch and after converting it
to Python rows before accepting it. Reject expiry even if the late result
would otherwise finish an empty file. Finish the Parquet phase on time before
adding its rows to the reader result.

Keep the one bounded Arrow iterator and its 256-row batch size. Opening,
pulling and decoding a batch can finish after the deadline; the next
checkpoint rejects the result, and cannot interrupt a native operation.
The existing resource checks remain cumulative across inputs, and the same
decoded row order, count, types and scalar encoding are returned on time.
Do not change the scalable, profiling or transformation readers. CLI and
MCP report writers run only after a complete load; their existing
publication contracts are separate. The MCP manifest, workspace and
report authorization checks remain in place.
