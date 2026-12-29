# Local verification: standalone Parquet validation read deadlines

Source: signed main `86e917d349034cea5435228ea3de195ecc6ccbe7` (merged #785).
The local and MCP ordinary validation paths both call
`validate_dataset_artifacts` and use the local dataset reader. That reader
already started its budget before inventory. The Parquet branch did not
check the budget while opening the file, inspecting the footer or reading
and converting batches. Scalable bundles bypass this reader.

The local patch wires the existing checkpoints through those phases. It uses
the captured MCP request deadline when available and checks it before the
local deadline. No additional read or new dependency is required.

## Fictional fixtures and compatibility

- Seventeen new cases exercise preflight, file open, footer group/column
  reads, iterator creation, returned batches, inspection and conversion,
  empty and nonempty exhaustion, time shared across files and timely mixed
  inputs. Existing tests cover cumulative admission and scalar encodings.
- Ordinary CLI rejects a late read before creating a report or overwriting
  a prior report. The independent review compared exact main with this
  patch on a fictional two-row Parquet bundle: reports were byte-identical
  and exit status, stdout and stderr matched in human and JSON modes.
- Strict SDK MCP validation of a generated, non-scalable two-row Parquet
  bundle uses a one-second request deadline with a 60-second local limit.
  Expiry at the Arrow return stops before inspection and conversion,
  exposes no values or workspace path, and leaves the bundle and report
  destination unchanged. The on-time SDK response, saved report and
  direct validation report agree.

## Local checks

- 553 focused tests passed, including validation, local file limits,
  portable scalar encodings, CLI and MCP validation, and documentation.
- Ruff and mypy passed. Strict OpenSpec validation passed all 35 items on
  this isolated branch; strict MkDocs and `git diff --check` passed.
- Independent review found no blockers. The final review reran all 17 new
  tests and recorded the reviewed prefixes: reader `ffd12ce2`, tests
  `cbe76bf5`, delta specification `179569a6`.

Delivery and baseline reconciliation remain open.
