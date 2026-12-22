# Apply the existing deadline during scalable Parquet validation reads

## Why

The opt-in scalable bundle validator creates an execution-policy budget and
checks it when it receives a row. Its Parquet reader may already have opened
the file, read an Arrow batch or converted a batch to Python rows after the
budget expired. An expired native result should not admit the next phase.

## What changes

- Pass the existing validator budget into the scalable Parquet read path.
  Check opening, schema acceptance, native batch advancement (including
  exhaustion), and conversion before admitting results to validation.
- Keep the original MCP request deadline when this reader serves a registered
  workspace validation request. Expiry raises the existing limit error
  before validation returns a report.
- Retain the execution policy's batch size, cumulative counters, existing
  manifest and integrity checks, and successful reports.

## Scope

Amend `artifact-contract` for the Parquet reader shared by CLI, MCP and
scalable recovery. Other reader formats, the ordinary Parquet reader, the
prior manifest verification phases and report publication remain separate.
The checkpoints do not interrupt a native operation.
