# Carry the CLI Parquet profiling deadline through publication

## Why

On merged PR #783, the shared Parquet profiler checks its local deadline
through its adapter work. The CLI drops that deadline when the adapter
returns. With a fictional file, `profile-parquet` continued safety checks
after expiry, then returned success and published a new profile or replaced
an existing one. Expiry during JSON serialization or filesystem sync also
returned success. PR #780 covers the MCP finalization path.

## What changes

- Start one local profiling budget before command preflight and keep it
  through the adapter, completed-profile safety checks, JSON serialization
  and atomic publication.
- Fail with the existing local profiling deadline error when a checkpoint
  detects expiry. Refuse publication before install or roll back an install
  that still belongs to this invocation.
- Keep the existing output formats and summaries for timely commands.
  Require `--overwrite` to replace an existing destination, including when
  a destination is created after preflight.

## Scope

This change covers the local `profile-parquet` command and its profile
artifact. It does not change the default direct Python adapter, the MCP
workflow, the standalone validation reader, or stdout handling after the
profile has committed. The deadline is cooperative; it does not interrupt an
Arrow, serialization or filesystem operation already running.
