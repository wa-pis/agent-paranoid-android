# Bound MCP validation reports by the request deadline

## Why

On `73c6a7b189322cae7c5a74330139b7ac840d2ac3`, strict MCP `validate_dataset`
returned success for a valid two-row fictional bundle when the request expired
during response preparation, report JSON serialization, or directory sync after
report installation. Both calls that requested a report left it on disk.

## What changes

Check one original MCP request deadline at the existing validation phase
boundaries and after building the response. Build and check the response before
serializing the optional report. Use the same deadline for report serialization
and the existing atomic publication checks. Publish only to a new workspace
destination; if publication expires, use the existing identity checks to
remove only the report installed by this call.

On-time responses and report bytes, CLI defaults, validation policies and work
counters stay the same. The change is limited to cooperative checks in the MCP
operation and its optional report write.
