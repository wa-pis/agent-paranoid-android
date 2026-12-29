# Bound MCP profile safety scans before inference

## Why

MCP `infer_dataset_spec` rejects an expired request at the end of profile
loading or safety inspection. Its inline loader and common post-load scan do
not pass that deadline into the safety helper, so the helper can start further
classification work after expiry.

## What changes

Pass the captured request budget to both existing scans of the completed
`DatasetProfile`. Saved inputs use the common post-load scan; inline inputs
use both. Keep the existing phases, privacy decisions, artifact contracts and
MCP tool arguments.
