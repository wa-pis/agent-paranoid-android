# Local verification

Fetched authoritative default `origin/main`:
`1f1d71a6787568f128a09c00fc0b79f6ab8f3f77`. The results below record the
prepublication local checkpoint. Final commit identity and remote checks are
recorded in the draft PR; delivery and baseline reconciliation remain open.

Final regression module: `tests/test_cli_artifact_no_overwrite.py`, SHA-256
`fa45aafebead4c388824d3073b8f68329fca540a23f85544c0c8033d64c7094a`.
Against a frozen export of the exact main runtime, its **22 default-refusal
cases failed with wrong success**, while **22 explicit-overwrite controls
and 11 uncontended controls passed**. Both default race windows failed for
all eleven command/format/adapter variants. The corrected runtime passes
all **55** new cases.

The broader focused compatibility run passed **446 tests**, including those
55 cases, CLI dispatch, I/O workflows, local profiling budgets, inference
publication, profile safety deadlines, SQL adapters/export, Parquet profiling,
the 36 validation-report race cases, contracts and architecture.

The races use real preflight and kernel installation. Each checks its own
uncontended artifact bytes, competing identity, input identity/bytes, sanitized
CLI failure and staging/rollback cleanup. Database profile acquisition returns
fictional aggregates with a driver that fails on attempted connection; SQL
export only writes a file.

Another **92 tests** passed: nine real direct-Python helper cases and 83
documentation/inventory cases. The helper matrix verifies the original omitted
overwrite default as well as explicit refusal/replacement for CSV profiles,
folder profiles and SQL export. Thus **538 distinct focused tests** passed.

Whole-repository Ruff, focused mypy for all three changed runtime modules,
strict MkDocs, all **35 strict OpenSpec items** and diff whitespace checks pass.
The current inventory is regenerated from actual task state. Existing
contract fixtures and activation patches are unchanged.

Independent review of all sixteen changed/new paths found no actionable
findings. The reviewer independently passed **318 focused tests**, Ruff,
diff checks and all **35 strict OpenSpec items**, verified the canonical
inventory, unchanged contract/activation fixtures and all three compatible
helper defaults, and asserted imports came from this worktree. These counts
overlap the primary run and are not added to its total.

Final review-state edits affect only this evidence, its task checkbox and the
generated inventory; runtime and test bytes remain those independently reviewed.
At that local checkpoint, delivery, committed-SHA review, remote CI and baseline
reconciliation were still open. The validation input/report-alias implementation
gap remains explicitly open as separate debt. No release, live-source access, dataset approval,
dependency upgrade or unrelated activation change is part of this work.

Publication preparation adds the required Unreleased changelog entry and
labels this evidence as historical; runtime and test bytes remain unchanged.
The draft PR records the final committed-SHA review and remote CI separately.

Focused reproduction in the locked development environment:

```sh
python -m pytest -q tests/test_cli_artifact_no_overwrite.py tests/test_cli_artifact_helper_compatibility.py
python -m pytest -q tests/test_documentation.py tests/test_openspec_inventory.py
ruff check .
mypy src/test_data_agent/io/commands.py src/test_data_agent/io/workflows.py src/test_data_agent/postgres_sql_export.py
mkdocs build --strict --site-dir /tmp/apa-cli-overwrite-docs
openspec validate --all --strict --no-interactive
git diff --check
```
