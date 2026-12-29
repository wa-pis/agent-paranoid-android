# Relational onboarding verification

This change ports the useful e-commerce work from draft PR #756 onto fetched
main `73f3d88e5a3f405f4ddbb89838a76d8569c70434`, retaining the #818 benchmark
fingerprint/per-file-byte/repeat gates. It does not import the old draft's CI,
documentation-builder housekeeping, roadmap or inventory snapshot. The current
inventory is regenerated from this actual tree; its independent active-ID guard
is explicitly extended, without relaxing existing archive/baseline checks.

## Behavior and limits

Before: inferred approximate money, parent row formula unrelated to saved items,
no grouped total check in the ETL rehearsal, stale two-table Russian guidance,
validation help selecting an existing protected generation report.

After: authored DECIMAL(8,2), native per-order aggregate, exact independent saved
item/order reconciliation (including empty orders), SQLite integer cents with
its own grouped reconciliation, four rejecting target mutations, same external
rules in generation/revalidation and fresh report filenames. EN/RU walkthrough
commands and expected result flags match. Seeded repeated workflows produce
identical CSV bytes. The historical five-rule benchmark has a separate fixture
byte-identical to `examples/relational_csv/rules.yaml` at the fetched base.

The runtime change is one help-example filename; generation models, engines,
public signatures, supported command registration, dependencies, version and
resource limits are unchanged. The example is specific to its three fictional
tables and refuses more than 10,000 rows per table. No source database is opened.

## Installed-wheel rehearsal

[Recorded results](installed-wheel-results.json) retain the candidate wheel
SHA-256, source-file and lock hashes, dependency versions, command return codes,
per-step elapsed time, CSV hashes and temporary-output cleanup.

The wheel was built with the already installed locked backend:

```bash
python -m pip wheel --no-deps --no-build-isolation --wheel-dir TEMP/wheels .
```

A fresh temporary environment was populated offline from the frozen lock and
cached dependencies, then the editable package was replaced by the built wheel:

```bash
UV_PROJECT_ENVIRONMENT=TEMP/venv uv sync --frozen --offline \
  --no-default-groups --no-dev --python PYTHON_3_13
uv pip install --python TEMP/venv/bin/python --no-deps --offline \
  --reinstall TEMP/wheels/agent_paranoid_android-1.8.2-py3-none-any.whl
```

With that environment's `bin` first on PATH and `PYTHONPATH`/`TDA_PYTHON` unset,
run the two checkout scripts from outside the checkout:

```bash
bash CHECKOUT/examples/relational_csv/run.sh TEMP/workflow-1
TEMP/venv/bin/python CHECKOUT/examples/relational_csv/check_etl.py TEMP/workflow-1/generated
```

Repeat with a fresh `workflow-2` destination and compare the three CSV hashes.
Both workflows use 12 rows per table and seed 24680. Environment creation,
installation, the first workflow and its independent SQLite audit took **2.562
seconds**; all steps and cleanup took **4.042 seconds**. Both seeded CSV outputs
matched, all four invalid target mutations rejected and temporary files were
removed. Wheel build time, downloads, human review and external participant time
are excluded. This cached local automated check is below the 15-minute standard
scenario target; it is not evidence that a novice user meets that target.

The first `uv build --offline` attempt was blocked by sandbox cache-write
permissions; the successful no-isolation pip build used the same installed
backend. No dependency pins were changed. Initial focused checks also found the
new active inventory missing and a mypy narrowing issue in the ported example;
both were corrected, preserving the original public contracts.

## Local checks

- 253 focused tests passed: examples, exact-money refusals, historical benchmark,
  CLI help workflow, documentation, OpenSpec inventory, public contracts,
  application architecture and activation-patch composition.
- Ruff passed on changed Python/example files; focused mypy passed on the parser,
  both example helpers and the benchmark driver.
- Strict MkDocs and `openspec validate repair-relational-onboarding --strict`
  passed; `git diff --check` passed.
- The additional bilingual command/result regression passed after that initial
  batch (1 test). Remote CI and independent exact-final-SHA review remain
  separate gates recorded in the PR.

External participant recruitment, task-specific ETL usefulness and a human audit
remain open in `project-evidence-and-onboarding`. The existing bilingual pilot
guides and scorecard provide the handoff; no participant result was invented.
