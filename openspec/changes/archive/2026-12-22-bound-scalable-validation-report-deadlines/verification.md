# Local verification: scalable CLI validation report publication

Source: signed main `7ec8ad2185ab64abb73469e7cc3d037726a7ebb7` (merged #789).
On a fictional Parquet bundle, the old CLI published a successful report
even when serialization finished after the execution-policy deadline.
The local artifact helper now passes one policy budget to scalable
validation and the existing JSON writer whenever a file report is requested.

## Fictional fixtures and compatibility

- Eight real CLI cases cover a new report and an authorized overwrite at
  four points: expiry when validation returns, expiry after JSON
  serialization, expiry after installation and directory sync, and success
  within the limit. In the late serialization and directory sync cases the
  clock moves from 50 to 61 seconds to detect a restarted budget.
- The six expiry cases failed on exact main because the CLI returned
  success. All eight pass with the patch. A late new report disappears
  after rollback, a replaced report is restored byte for byte, and errors
  include no input values or report path. The tests verify that no staging
  files remain and the input bundle bytes stay unchanged.
- Six comparisons with exact main cover CSV and Parquet with creation,
  overwrite and stdout-only output. CLI output and the report bytes match
  in every case. The separate review also confirmed that a no-output
  scalable call still creates one validator-owned budget and writes nothing.

## Local checks

- 255 focused tests passed, including the previous Parquet read cases,
  ordinary validation, MCP, path policy and scalable bundle tests. Ruff and
  mypy passed.
- Independent review reported no findings and passed 201 tests. Reviewed
  SHA-256 prefixes: command helper `2085da917382`, scalable validator
  `692de3535ad7`, Parquet regression `438b8943c242`, report regressions
  `5ec04bf27e6d`, design `e910560209de`, and specification delta
  `ad4f427f18a5`.

Delivery and baseline reconciliation remain open.
