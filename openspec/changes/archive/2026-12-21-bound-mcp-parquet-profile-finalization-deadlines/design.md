# Cooperative finalization checks

`profile_parquet` already captures an invocation budget for preflight and
publication. After the adapter returns, read the entity name followed by each
field name in order. Check that budget before and after each classifier.
Retain the existing sensitive-name refusal while the request is in time.

Supply the same budget to the existing completed-profile safety scan. The
scan checks each field and returns before the server starts preparing the
metadata response. Reuse the JSON artifact writer with the same budget and
`overwrite=False`. It checks after the summary and before model serialization,
then again before handing serialized JSON to the bounded text writer.
The profile keeps its existing indented JSON. Publication continues to use
the same bounded atomic writer and rollback checks.

These are checkpoints on the MCP finalization path. The adapter's own
profiling limits, evidence and row-group traversal stay as they are. Native
Parquet operations and individual summary or serialization calls remain
cooperative. The SDK's later response handling is outside this scope.
