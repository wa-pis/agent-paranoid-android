# Local verification: ordinary CSV validation reads

Source: signed main `efcea0938af251bffecf4bfd73e3b94e98d075ba` (merged #791).
All five push workflows passed on that commit. The input reader already had
one local deadline for inventory, but its CSV branch ignored it after admission.

The nine new tests use fictional CSV data and a deterministic clock. Eight
failed on the exact source tree; one timely MCP compatibility case passed.
Both late CLI cases returned exit code 0 on the source tree, including
authorized replacement after late exhaustion. MCP reported an expired
request only after the remaining rows had been read.

With the patch, all nine pass. Rejection covers encoding and header admission,
conversion, empty and nonempty exhaustion, time shared across files, report
creation and overwrite, and the original strict MCP request deadline.
Expiry leaves inputs and existing report bytes unchanged. The timely MCP
case retains its validation report. Filesystem and CSV calls remain
cooperative boundaries.

The local regression run passed 376 tests across CSV encoding and validation,
the Parquet and scalable readers, CLI and MCP adapters, and agent recovery.
Ruff, mypy and the strict documentation build passed.

Independent review found no issues and passed 232 focused tests. Eleven
real CLI runs matched the exact source tree in exit code, output and report
bytes. These covered UTF-8 BOM, semicolon-delimited Latin-1, and typed CSV
with JSON inputs, plus the existing row-count and row-width limit errors.
Input file hashes were unchanged.

Delivery and baseline reconciliation remain open.
