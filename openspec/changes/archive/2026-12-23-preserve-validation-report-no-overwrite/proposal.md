# Retain overwrite permission through validation report publication

## Why

On signed main `8b9fbb9716efb32b250e4e056e29fff346149c7d`, local
`validate --output` passes the caller's overwrite flag to destination
preflight but omits it from the JSON writer call. That writer defaults to
replacement. A report created by another writer after successful preflight
can therefore be replaced without `--overwrite`, for both ordinary and
scalable validation.

## What changes

- Forward the existing explicit overwrite flag to the existing atomic JSON
  report writer, alongside the retained validation deadline.
- Refuse competing destinations by default, including the final installation
  race, without changing their bytes or identity.
- Retain authorized overwrite, deadline rollback and timely report bytes.

## Scope

Affected specification: `artifact-contract`. The runtime change is one
argument in `io/commands.py`. The existing writer already implements atomic
publication only when the destination remains absent. No new filesystem
primitive, dependency, budget, input read, MCP behavior or recovery behavior
is needed. Only generated fictional bundles are used for regression evidence.
