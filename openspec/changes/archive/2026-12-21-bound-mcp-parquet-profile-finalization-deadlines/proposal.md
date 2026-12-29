# Bound finalization of MCP Parquet profiles

## Why

On `2e6b067b1f4134335f393e9f1d70b99f088f74d5`, a strict MCP request with a
four-field fictional Parquet file continued through name checks, profile
safety checks, summary preparation or JSON serialization after its deadline.
The existing writer eventually refused to publish. Expiry during JSON
serialization still let the text writer start.

## What changes

Keep the captured MCP request and existing local profiling time limit through
post-adapter schema-name checks, completed-profile safety, the response
summary and atomic JSON publication. Stop at checkpoints before starting
another candidate or phase. Use the same serializers, privacy classifiers,
profile metadata, artifact bytes and no-overwrite publication.

Changes to adapter traversal, native decoding and CLI profiling are outside
this proposal.
