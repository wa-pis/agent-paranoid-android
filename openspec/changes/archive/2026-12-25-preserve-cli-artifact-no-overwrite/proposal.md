# Retain overwrite permission through standalone CLI artifact publication

## Why

On fetched main `1f1d71a6787568f128a09c00fc0b79f6ab8f3f77`, several
standalone CLI commands pass `--overwrite` to preflight but omit it from
publication. Existing writers default to replacement. A competing artifact
created after preflight can therefore be replaced without permission.
This is reproduced across eleven command/format/adapter variants.

## What changes

- Forward the explicit CLI choice through inference, CSV/folder profiling,
  PostgreSQL and query profiling, relationship discovery and SQL export.
- Add keyword-only `overwrite=True` to the three internal helpers that lack
  it, retaining their previous direct-Python replacement default.
- Preserve competing bytes and identity by default, including at the final
  installation syscall; retain explicit replacement and cleanup.

## Scope

Affected specification: `artifact-contract`. There is no new filesystem
primitive, source read, database authority, dependency, public command or
package-root API. Parquet profiling and validation already forward the flag.
The confirmed validation input/output-alias admission defect remains separate
open debt. MCP and private generation-bundle staging retain their policy.
