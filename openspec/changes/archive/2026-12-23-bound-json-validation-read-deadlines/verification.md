# Local verification: ordinary JSON validation reads

Source: signed main `4af442d842d6cdc6de5b7c9f552cfd3488ae5ab9` (merged #793).
All five push workflows passed on that commit. The ordinary reader checked
inventory time but did not check the budget during JSON reads or inspection.

Twelve tests exercise fictional inputs and a deterministic clock. On the
exact source tree, the nine expiry cases failed and the three on-time
compatibility cases passed. The CLI returned exit code 0 on late input,
created a report after a late read, and replaced a report after late row
inspection. MCP ultimately rejected a request that expired in parsing,
but still inspected rows first.

With the patch, all twelve pass. The original deadline covers bounded
text reads, the depth scan, native decoding, nested inspection and the
remaining time across files. The strict MCP request stops before inspection.
Late reads leave source files and existing report bytes unchanged. The
timely tests preserve escaped quotes across a scan boundary, existing
limit error precedence and MCP report content.

The local regression run passed 363 tests across ordinary and scalable
validation formats, shared input limits, CLI and MCP adapters, portable
artifacts, and agent recovery. Ruff, mypy and the strict documentation
build passed.

Independent review found no issues and passed 337 focused tests. Fourteen
real CLI comparisons matched the exact source tree in exit code, output,
and report bytes, including timely JSON and mixed JSON/CSV reads and
existing limit and syntax errors. Five hundred deterministic nested
inputs preserved scalar counts and first-error ordering under varied
limits. Input files were unchanged.

Delivery and baseline reconciliation remain open.
