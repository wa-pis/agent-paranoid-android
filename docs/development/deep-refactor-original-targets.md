# Original deep-refactoring targets: resumed program

The owner explicitly resumed this program on 2026-12-30, with hourly checks and
one summary per Europe/Samara date. Release, tags and packages remain prohibited.
The existing technical GO covers only qualified main
`21e4b9c80f3ee7c5a439bc27222326569c457879`, not completion of these targets or
acceptance of changed source. Historical reports remain unchanged.

## Baseline and completion criteria

| Production metric | Original baseline | Qualified main21e | Completion threshold |
| --- | ---: | ---: | ---: |
| Physical Python LOC | 42473 | 42494 | <=40349 (at least 5% reduction; original goal 5–10%) |
| Total Radon function CC | 10165 | 10158 | <=9148 (at least 10% reduction) |
| F functions | 17 | 16 | <=8 |
| E functions | 22 | 23 | <=21 |
| Exact function-body clone groups | 5 | 5 | Remove confirmed business-logic duplication; justify intentional adapters |
| Eager / eager+deferred SCC | 0 / 8 | 0 / 7 | No new cycles |
| Statement coverage | 92.99% | 93.00693278215562% | Preserve coverage; investigate unexplained loss |

The remaining measured gap at restart is **2145 production lines and 1010 CC**,
eight F functions and at least two E functions. This is an unmet goal, not a
forecast that the first extraction will achieve it. Main21e has 185 Python files
and 1561 AST functions. New helpers count in every whole-package total.

Use `scripts/audit_package.py`, Radon **6.0.1**, and
`scripts/inventory_imports.py`, as in the historical census. Keep source scope,
physical lines, nested function treatment, class exclusion, and eager/deferred
import definitions. Tests/docs reduction does not count toward production goals.
Formatting compression, deleting useful comments or moving source outside the
census is not substantive refactoring.

## Delivery and ownership

Work starts from freshly fetched main21e in isolated feature worktrees. The
original clean checkout `codex/prepare-1-9-resource-evidence` at `8579e0ab` is
preserved (0 ahead / 72 behind main). File-level task claims and automation
memory are outside production code. Unknown ownership is not permission to
modify overlapping work. Draft #756 overlaps CLI parser work; do not duplicate it.

The first bounded increment consolidates genuinely repeated PostgreSQL/Trino
configuration parsing, preserving diagnostic types/messages, explicit/JDBC
precedence, secret laziness, allowlists and resource budgets. Follow it with
focused cross-source tests, whole-package net measurements, independent review
and exact-head CI. This does not change SQL capabilities or require a database.

Further investigation candidates include aggregate normalization and coherent
high-complexity policy ownership. Their savings are not established. Splitting F
functions often adds to total CC; do not present that as progress on both goals.
The five exact-clone groups are small; meaningful model/MCP adapters may require
an explicit reviewed disposition instead of unnecessary abstraction.

## Acceptance and continuing work

The program remains **in progress** until the numerical thresholds and safety,
compatibility, duplication, cycle, coverage and performance gates are satisfied
for the complete reviewed source. Use the same deterministic workloads and
resource limits; investigate reproducible performance regressions over 5% with
measurement noise considered. Do not run large workloads just for the schedule.

New source requires fresh applicable release checks, independent exact-SHA
review and artifact hashes. Old main21e/e91 receipts are not renamed. Prepare
reviewed PRs; merging new main changes requires a corresponding owner grant.
Publication and owner-signed acceptance remain separate. Human audit, external
pilot and other unavailable external evidence stay open.

The resumed automation continues work after individual PASS checkpoints. It
stops autonomous changes only after the original program passes its complete
GO/NO-GO, then observes until the next owner decision. Daily delivery markers and
known-issue notifications are preserved, including the already delivered summary
for 2026-12-30.

## Increment 1: shared SQL configuration

Implementation source: `ebee69b22d48b1a3ac6a16628965398020e86a81`. The program
branch integrates the same production bytes. `core.sql_config.SqlConfigParser`
owns common text/JDBC and boolean parsing; PostgreSQL and Trino retain their
diagnostics and configuration composition. Ports, allowlists, authentication and
numeric budgets are unchanged. Architecture checks register the shared owner
and require both adapter dependencies without allowing transport imports below it.

| Whole production package | Before | After | Net change |
| --- | ---: | ---: | ---: |
| Python files | 185 | 186 | +1 |
| Physical LOC | 42494 | 42473 | -21 |
| AST functions | 1561 | 1559 | -2 |
| Total Radon function CC | 10158 | 10143 | -15 |
| F / E functions | 16 / 23 | 16 / 23 | unchanged |
| Eager / eager+deferred SCC | 0 / 7 | 0 / 7 | unchanged |

The focused configuration/authentication/architecture suite passed **193 tests**.
After adding the shared owner's architecture registration, that suite's
architecture portion was checked separately: **64 passed**. These overlapping
counts are not added. Ruff and mypy for the changed production sources passed.
A frozen-baseline executable comparison covered **1805 fictional cases**
with matching results and error contracts. No references to the removed private
helpers remain; the existing public Trino boolean helper is preserved.

The package census uses the same Radon 6.0.1 and import-inventory method. This
checkpoint does not claim a fresh full-suite coverage measurement, benchmark,
build, remote CI PASS or release readiness. Independent exact-composition review
and applicable CI remain delivery gates. The remaining numerical gap is **2124
LOC and 995 CC**, with F/E goals still unmet. The program remains in progress.
