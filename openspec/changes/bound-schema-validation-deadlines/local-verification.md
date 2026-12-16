# Local verification: schema deadline enforcement

Recorded 2026-12-16 (Europe/Samara). Source: freshly fetched default `origin/main`,
`26bf4e65697aa08015ae33fe50a1282d464fee2f`. Candidate branch:
`codex/reconcile-refactor-debt`. This is an uncommitted local candidate, not a
new Git commit, remote-CI result, release or dataset authorization.

## Reproduction and correction

Six public-path regressions were written and executed before runtime edits.
All six failed because schema traversal continued type checks after a controlled
one-second clock expired: six rows by two fields and one row by twelve fields
through `validate_dataset`, `generate_dataset`, and mandatory generation with
optional reports disabled. The original implementation checked all twelve
cells, eleven after expiry. Subsequent validation rejected the public runs;
this is evidence of delayed cooperative rejection, not successful publication.

The helper now checks its caller deadline at entry/completion and within entity,
field preparation, row, primary-key and cell traversal, including continuation
paths. Both reconciliation calls and the batch final schema call forward the
same invocation budget. Schema uses `check` without charging or resetting native
or business-rule work. A two-argument internal call receives a bounded default.
The six frozen regressions pass after the correction.

There are 24 new schema cases and 12 added transformation cases. Together with
the existing final-transformation-budget cases, the focused pair passes
**54 tests**. Coverage includes field preparation, empty/completion boundaries,
missing entities, malformed/mismatched rows, nullable cells, primary keys,
final-cell expiry, explicit caller identity, exhausted rule allowance and
ample-budget ordered errors/deterministic results/input immutability.

Fictional CSV, Parquet, frozen PostgreSQL and frozen Trino cases cover single
and batch consumers. A separate four-source batch check arms expiry only after
both sources finish, exercising batch final schema independently of projection
validation. The temporary CSV publication failure leaves no destination.
Existing sanitized executor/publication errors and the batch limit-error
propagation boundary remain intact. No live query, provider, operational
approval/receipt issuance or real data was used.

## Executed local gates

Environment: CPython 3.14.2; frozen `uv.lock` with all/dev/docs installed offline.
No dependency or version changes.

- `PATH="$PWD/.venv/bin:$PATH" bash scripts/check_release.sh`: exit 0;
  **6,546 passed, 25 skipped**, **92.46% coverage**, above the 85% gate.
  This includes Ruff, mypy (178 source files), compilation, dependency licenses
  and compatibility, direct safety boundaries, complete tests, operational
  resource budgets, both generated-schema freshness checks and quickstart smoke.
- Representative operational phases: profile 0.396 seconds / 2,579,420 peak
  traced bytes; generate 0.320 seconds / 2,566,780 bytes; validate 0.212 seconds /
  305,568 bytes. Each is below its 15-second / 256-MiB regression ceiling;
  these are finite local measurements, not capacity or peak-RSS guarantees.
- `.venv/bin/python -m mkdocs build --strict`: exit 0.
- `OPENSPEC_TELEMETRY=0 openspec validate --all --strict --no-interactive --json`:
  **34 passed, zero failed** (27 baseline specs and seven change entries,
  including the template). Informational template/requirement-length notes do
  not invalidate these results.
- `git diff --check`: exit 0.

The runtime and both budget-test files were frozen before the complete gate;
their hashes are recorded in the [independent review](independent-review.md).
Final verification/review records, task checkboxes and inventory are subsequent
documentation bookkeeping, checked separately with the affected documentation,
archive/inventory, strict-docs and OpenSpec gates.

## Independent review

A separate reviewer authored none of the runtime, budget tests or new proposal.
Its frozen old/new comparison found **zero mismatches across 1,000 ample-budget
cases**, including reports, ordered diagnostics, seeded generation and all
four fictional batch source formats. Four independent controlled-clock probes
confirm the intentional earlier refusal. Its focused set passed **173 tests**.
No remaining finding was identified; see the scope and exact byte bindings in
the [review record](independent-review.md). The archive bookkeeping has a
separate independent audit; neither author self-reviews its own changes.

## Remaining delivery and limits

The change remains active: commit, push, remote CI and reviewed merged delivery
are not complete or claimed here. The three older refactor changes were already
delivered in PR #757 and are archived separately with exact baseline evidence.
Their successful remote checks do not certify this new candidate.

This scope checks the cooperative schema deadline only. Existing normalization
and privacy loops are separate; no hard CPU/memory preemption, new source
access, approval, activation, registration, resource ceiling or release follows.
