# Reuse the captured deadline for legacy profile normalization

The MCP inference handler passes its existing invocation budget to the inline
payload loader and workspace-confined saved-profile loader. The JSON adapter
forwards it only when its existing dispatch selects the legacy `columns`
shape. Current profile/spec detection order, parser and size checks, and
inference arguments remain unchanged. Other callers of the legacy normalizer
may continue to omit the optional budget.

The legacy adapter checks the deadline while traversing its existing metadata
and after classifier results, before more normalization work or completed-profile
safety checks can start. Work already inside a single classifier or model/parser
operation is cooperative. The shared numeric-summary privacy check inspects
at most four existing fields and remains one operation at this boundary.
No work counters are consumed or reset, and no budget
is recaptured. The previously bounded safety, planning, and publication phases
keep their existing checkpoints.

Deadline errors follow the existing sanitized MCP route and have no authority
to publish an artifact. Timely completion preserves ordering, unknown evidence,
privacy decisions and deterministic artifact bytes.
