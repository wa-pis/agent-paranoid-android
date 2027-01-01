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

The program initially started from freshly fetched main21e in isolated feature
worktrees. Subsequent increments preserve the last reviewed composition and
unmerged commits, integrating the freshly fetched remote default into a clean
feature branch while retaining stacked PR dependencies. The original clean
checkout `codex/prepare-1-9-resource-evidence` at `8579e0ab` is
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
and applicable CI were separate delivery gates. Exact composition
`61f2d063ded582bda3abb9f165705af7d2944867` subsequently passed independent
technical AI review and PR #838 CI: 50 successful checks and five skipped on
2026-12-30. Python 3.11–3.15, package/optional-dependency, container,
documentation and security workflows passed. Precise fresh coverage and release
preflight are not inferred from status metadata. PR #838 remains unmerged.
The remaining numerical gap at this checkpoint is **2124 LOC and 995 CC**, with
F/E goals still unmet. The program remains in progress.

## Increment 2: relational scenario capacity preflight

Original implementation: `71cd2ad4b3b899c0c17f623639229f5210075571`, based on
the first increment. A typed private phase owns static eligible-child, generated
parent-key capacity and ordinal fan-out checks. Selection, mode/type policy,
key-writer checks and the original budget retain their order. Empty declarations
retain their original behavior. Independent exact-commit AI review passed.

The focused preflight/execution/activation suite passed **94 tests**; Ruff and
strict mypy passed. Immutable-baseline comparison matched **4912 fictional
metadata cases**, including plan hashes, error chains, cumulative work, exact
budget/deadline traces, ordinal limits, input immutability and RNG state. A
structural AST comparison also confirmed the extracted phase and caller order.

Measured independently from the same base: **+13 production LOC, +1 total CC,
F16→15, E23 unchanged**. The original CC48 function becomes CC21 and its capacity
phase CC28. This improves phase ownership and the F threshold; it increases
total LOC and total CC. It establishes no new full-suite coverage or benchmark.

## Increment 3: SQL aggregate normalization

Original implementation: `6eb2fc7216a6638d52ca0fc8a2772408e068e0cd`, also based
on the first increment. A pure typed owner shares strict integer/count and
numeric-shape normalization between PostgreSQL and authorized SQL-query
profiling. Adapter diagnostics and boolean encodings remain separate; temporal
policy remains with each caller. Query construction/fetching is unchanged.

The cross-adapter/profiler/temporal/architecture suite passed **231 tests**;
changed-source mypy and Ruff passed. **9874 fictional frozen-baseline cases**
matched output types and ordered fields, diagnostic type/message and exception
chains. Cases include conflicting counts, boolean encodings, prevalence and
magnitude ordering, suppressed shapes and different all-null temporal contracts.
Independent technical AI review passed the exact original commit.

Measured independently from the first increment: **−4 production LOC, −12 total
CC, E23→22, F16 unchanged**. Source files increase by one; new helpers count in
all totals. Import SCC0/7 and five exact-clone groups are unchanged.

These increments need a fresh complete-composition census, independent
exact-SHA review and applicable CI. Test counts overlap and are not summed.
They do not complete the original numerical goals.

## Increment 4: detached privacy-error policy

`core.detached_errors.raise_detached` shares 32 miniature error boundaries in
15 transformation modules. It receives an already-created value-free exception,
clears ambient context and reraises it. Error classes, arguments, explicit
causes, suppression flags, notes and identity are preserved. Outer handlers,
cleanup and limit propagation are unchanged. The extra helper traceback frame
is intentional; traceback frame identity is not claimed to be equal.

Before the change, **822 focused characterization tests** passed; afterward,
**849 focused tests**, Ruff and strict mypy of 16 production sources passed.
Frozen-baseline comparison matched **1536 miniature cases and 65 real-boundary
and cleanup cases**. An AST comparison confirmed that production changes are
limited to the 32 miniatures and 15 imports. The counts overlap and are not
added. Whole-package effect measured separately from the first increment:
**−101 production LOC, −30 total CC**, F16/E23 and SCC0/7 unchanged.

The integrated architecture gate registers the shared lower-layer owner and
requires all 15 consumers to import it. Complete-composition measurements,
independent review, coverage and release checks remain separate gates.

## Four-increment composition checkpoint

The same complete-package census, including every new helper, reports:

| Production metric | Qualified main21e | Current composition | Net change |
| --- | ---: | ---: | ---: |
| Python files | 185 | 188 | +3 |
| Physical LOC | 42494 | 42381 | −113 |
| AST functions | 1561 | 1561 | 0 |
| Total Radon function CC | 10158 | 10102 | −56 |
| F / E functions | 16 / 23 | 15 / 22 | −1 / −1 |
| Exact clone groups | 5 | 5 | 0 |
| Eager / eager+deferred SCC | 0 / 7 | 0 / 7 | 0 / 0 |

Production source digest:
`6259cb6cb1714b5889c348985cd139381e82acbc8d84a277ee4fb53bc491b760`.
The composition has **2032 LOC and 954 CC still to remove**, seven further F
functions to reduce and at least one further E function. Against the original
baseline, LOC reduction is 92 and CC reduction 63. Numerical goals remain open.
The composition's documentation/inventory/architecture suite passed **174
tests**; whole-tree Ruff and compileall passed. Independent exact-SHA review,
remote CI, precise coverage and fresh no-publish release checks are separate
gates. New evidence qualifies this checkpoint only, not the whole future program.

## Exact-clone disposition under review

The census still finds five small groups. These proposed dispositions need
independent review and do not claim a zero-clone result.

| Group | Proposed disposition |
| --- | --- |
| `DatasetProfile.entity` / `DatasetSpec.entity` | Retain five-line typed lookup adapters: distinct profile/spec returns, list order and `KeyError(name)` remain explicit. Model validation already shares policy below them. |
| `EntityProfile.field` / `EntitySpec.field` | Retain typed lookup adapters for the same reason; a generic model hierarchy solely for these bodies adds no domain-policy owner. |
| `FieldProfile.serialize_optional_fields` / `CSVColumnProfile.serialize_optional_fields` | Retain the six-line Pydantic hooks for now. Future shared optional-metadata serialization needs schema/JSON equivalence evidence. |
| Generator/Trino `_new_transport_*work_budget` | Retain explicit transport admission adapters. Both delegate charging and policy to `QueryWorkBudget`; no budget implementation is duplicated. |
| Generator/Trino `_current_transport_*work_budget` | Retain server-local request-context adapters. Each resolves its own MCP server instance; combining them must not share request state or initialize transports below their layer. |

## Completed gates for the four-increment checkpoint

Exact composition `0e9c1775d41d25dba72765da2243d6d2781cae62` passed independent
technical AI review and PR #839 CI: 51 successful contexts and five skipped.
No-publish release preflight
[`52712286902`](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52712286902)
checked out that candidate through its explicit input; the workflow definition
came from main21e. `scripts/check_release.sh` passed with **8198 tests and 35
skipped**. Python 3.12 statement coverage was **23108 statements, 1587 missing:
93.13224857192314%**, above both the original minimum and qualified main.
Retrieved wheel/sdist hashes matched their manifest; both contained the exact
188 candidate Python sources. Installed-wheel checks passed. These receipts
qualify the four-increment checkpoint only. They do not qualify subsequent
changed source, complete the original program, authorize a merge or publish a
release. PR #838 and PR #839 remain unmerged at this observation.

## Increment 5: per-entity capacity forecast

Implementation: `5291e08b1179209544ebe97f25dc022bf5163ca4`, based on the reviewed
four-increment composition. A typed private helper owns one entity's file,
logical-payload and optional PostgreSQL forecast. Global admission, identifier
domains, relationship context, assumptions, fingerprinting and aggregation
remain in `estimate_capacity`. Entity results are constructed eagerly in their
original order. Field widths, arithmetic and physical-layout guards retain
their evaluation and error order, including PostgreSQL guards in logical mode.
The helper adds no generation, I/O, budget or RNG dependency.

| Whole production package | Before | After | Net change |
| --- | ---: | ---: | ---: |
| Python files | 188 | 188 | 0 |
| Physical LOC | 42381 | 42398 | +17 |
| AST functions | 1561 | 1562 | +1 |
| Total Radon function CC | 10102 | 10103 | +1 |
| F / E functions | 15 / 22 | 14 / 22 | −1 / 0 |
| Exact clone groups | 5 | 5 | 0 |
| Eager / eager+deferred SCC | 0 / 7 | 0 / 7 | 0 / 0 |

The former CC53 function becomes CC25 and its entity phase CC29. This improves
phase ownership and the F threshold while increasing LOC and total complexity.
The original goals still require **2049 LOC and 955 CC removed**, six further F
functions reduced and at least one further E function. Exact clone groups and
SCC components are unchanged. Production digest:
`a9fb19514f13c9ce2d78ea4441f5d332caa6dd5e0d6bf546e33b0f73017ab697`.

The focused forecast/identifier/CLI suite passed **80 tests** against both the
unchanged baseline and implementation; Ruff and strict mypy passed. An immutable
baseline comparison matched **4014 fictional metadata cases**, including 26
error outcomes, ordered calls, exact typed results/fingerprints, input
immutability and RNG state. A separate AST comparison confirmed the extracted
body and remaining orchestration. These overlapping checks are not added.

A comparable metadata-only timing check was deferred after a resource check
found an unidentified Python process using a full CPU. No benchmark or
performance PASS is claimed. Fresh exact-composition review and CI, precise
coverage and eventual full-program performance/artifact qualification remain
separate gates; the previous checkpoint's receipts are not rebound to this code.

## Actual merged-main checkpoint, 2026-12-30

Regression repair [#844](https://github.com/wa-pis/agent-paranoid-android/pull/844)
and the complete integration
[#845](https://github.com/wa-pis/agent-paranoid-android/pull/845) passed independent
exact-SHA review and fresh CI, each with 51 successful checks and five skipped.
The integration retains every original commit from #838, #839 and #840. GitHub
marked #838 merged; #839 and #840 were closed as integrated through #845 after
GitHub rejected changing their base because no new commits remained. Original
branches were retained. No separate merge of #839 or #840 is claimed.

A fresh complete census of actual main
`f99231876089c4b24c5e58fefb0546b99d16731e` used the same tracked
`audit_package.py`, Radon 6.0.1 and `inventory_imports.py` methods, including all
helpers and nested functions. It reports 188 production Python files, 42398
physical lines, 1562 AST functions and total CC10103. Radon A/B/C/D/E/F counts
are 1013/242/191/67/22/14. There are five exact clone groups, zero eager cycles
and seven components when deferred imports are included. The production digest
matches the reviewed #840 checkpoint above; this observation was measured on
merged main rather than renamed from an earlier receipt.

The original baseline and goals remain unchanged. The remaining gap is 2049
production lines, 955 CC, six F functions and one E function. Fresh main release
checks, precise coverage, final comparative benchmarks and installed-artifact
acceptance remain separate work; integration does not complete the programme.

The #841 escape was caused by documentation-only classification skipping heavy
tests while the docs job omitted activation composition. The existing docs
contract step now always runs the complete activation-patch module. Historical
patches and strict-argument assertions remain unchanged. A separate existing
TTY test now waits within its original 15-second deadline rather than requiring
output each second; all 68 assertions and both deadlines were retained, with a
quiet-start regression case. #842 was updated onto fixed main for fresh CI and
remains outside the merge authorization.

## Increment 6: one synthetic identifier-domain owner

The existing generation owner now provides the private lexical ordinal map to
ordinary, tiled, scalable and relational generation and scalable validation.
Each call stays at the previous expression's evaluation point. Capacity's
separate list-cardinality semantics are intentionally retained. No RNG draw,
source read, policy activation, callback or resource checkpoint is added.

Scoped measurements including the new helper give **−6 production LOC, −15
total CC and +1 AST function**. Scalable validation moves from F44 to E40:
**F decreases by one while E increases by one**. This is a shared-policy change,
not elimination of all high-complexity work. Test code is counted separately:
the two new differential modules add 443 lines and 57 parametrized cases.

A fresh complete candidate census reports 188 production files, 42392 LOC,
1563 AST functions and CC10088; A/B/C/D/E/F is 1014/243/190/67/23/13. Exact
clone groups and eager/deferred components remain 5 and 0/7. Production digest:
`2f1cb6dac1941427f774735382fb31450f2410a52cf4c0699b46945ba5d47a0d`.
The unchanged targets still require 2043 LOC, 940 CC, five F functions and two
E functions to be removed from this candidate. This is not a merged-main or
final programme qualification.

The five-consumer focused suite passed 142 tests, including the new cases.
Before/after comparisons cover exact rows and reports, RNG/Faker states,
budget/key/RSS traces, lexical and duplicate-key ordinals, relational bindings,
CSV/JSON/Parquet, pre-map rejection and live schema/PK changes after callbacks.
Earlier overlapping 86-test evidence is not added to this count. Final complete
SHA review, CI and release qualification remain separate gates. The broader
47-candidate investigation, including every current F/E function, retains
unproved savings as unknown; its Vulture and Rope alternatives are not treated
as implemented reductions.
