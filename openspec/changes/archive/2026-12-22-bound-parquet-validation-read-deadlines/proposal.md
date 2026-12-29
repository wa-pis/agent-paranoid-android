# Bound standalone Parquet validation reads by the existing local deadline

## Why

The ordinary local dataset reader creates a finite local budget before
enumerating its files. The Parquet branch still reads its footer, advances
Arrow batches and converts rows without consulting that deadline. The reader
serves ordinary CLI `validate`, MCP `validate_dataset` and local review
workflows. It is separate from the Parquet profiler and is not
used for scalable bundles.

## What changes

- Carry the reader's existing deadline, including an active MCP request
  deadline captured by the reader, through opening Parquet files,
  checking footer limits, advancing and inspecting batches, and converting
  each admitted batch to Python rows.
- Discard a late result before starting the next phase or returning a
  partial dataset to validation. Keep the existing local and MCP limit errors.
- Keep the 256-row streaming batch limit, cumulative row/cell/byte
  accounting, decoding and successful reports. Timely callers use the
  same input format and API.

## Scope

This change updates the `artifact-contract` capability. It does not expand
deadlines for CSV/JSON payload reading, scalable bundle validation,
Parquet profiling or transformation input. The subsequent validation
engine retains its own existing execution budget. No new dependencies or
hard interruption of a native operation.
