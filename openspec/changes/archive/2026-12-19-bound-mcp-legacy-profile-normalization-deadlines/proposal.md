# Bound legacy profile normalization during MCP inference

## Why

Strict MCP `infer_dataset_spec` can accept a legacy profile with a top-level
`columns` list. Normalizing that metadata classifies top values and may build
masked or categorical evidence before the deadline-aware completed-profile
scans. On `494a4c54`, both saved and inline fictional requests started three
more classifications after the deadline expired in the first classifier.

## What changes

Pass the original inference budget into legacy normalization on both input
paths. Stop at cooperative checkpoints inside existing metadata traversal,
while retaining the same privacy policy, metadata shape, output bytes on time
and sanitized deadline error. Other callers keep their existing behavior.
