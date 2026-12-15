# Local verification, 2026-12-15

## Base and exact change

Freshly resolved/fetched `origin/main`:
`6b20ab6c1efe5fac495e15262673e87275086e1b`. Branch:
`codex/fix-transformation-validation-budget`; HEAD unchanged, divergence 0/0.
A separate worktree retains a byte-identical copy of previous uncommitted work;
the original decomposition checkout remains unchanged with complete manifest
`6e1d9c3f9a5c3598a347215878896a4f8758b2a72d052841dd20615504858de3`.

The only production change is `budget=budget` on the existing final projection
`assert_generated_dataset_valid` call in `_finish_execution`. Removing that
keyword exactly restores the previous full-module AST and bytes. No new budget,
clock, helper, import, route, public signature, action, receipt, byte limit,
registration, row accumulation or publication owner is introduced. Standalone
validation defaults remain unchanged. The final caller checkpoint remains.

Before executor SHA-256:
`e1e59c1eba43310008fddefed5caaa73eb4b93049956e5b610b5d6f0a79cdcb5`.
Corrected executor:
`86ef06b2837adcbb3ab536e3679f659ac433fad3aef71ba7b230e3e10cbfe0ba`.
Permanent regression file:
`afdf8a676cc3bd25655b48f6b2739af4091b2b3b4dbda437e1eddd6240b822f6`.

The same invocation counter and clock now reach real mandatory reconciliation,
including budget-aware business, relationship, constraint and scenario checks.
Previously uncharged final work can exhaust a tight allowance. This deliberately
changes accounting and the point of refusal; it does not preserve old nested
budget traces or certify stronger resource ceilings. Existing error sanitization
(including GenerationLimitError caught as ValueError) remains unchanged.

## Reproduction and project checks

On unchanged code, 344 existing focused tests passed. The new frozen regression
file reproduced **16 failures / 2 passes**: eight caller-identity routes, six
cumulative real-work cases and two controlled deadlines inside nested validation.
After the keyword correction, the identical file passed **18 tests**; combined
focused coverage passed **362 tests**. Tests use actual validators/live cost
calibration, two policy projections, CSV/Parquet/frozen PostgreSQL/Trino snapshots,
single/batch execution, safe publication refusal and seeded result checks.
No live database/provider or source-path reopening is needed.

On CPython **3.14.2**, final `scripts/check_release.sh` passed:
**6508 passed, 25 skipped**, coverage **92.46%**, in 304.19 seconds for pytest.
Ruff, mypy (178 source files), compile, dependency licenses/compatibility,
direct privacy/SQL gates, operational budgets, schema freshness and synthetic
quickstart passed. Also passed: `uv lock --check --offline`, strict MkDocs and
all **36** strict OpenSpec items. Final documentation/task bookkeeping is checked
separately after that complete code/test run.

The first combined run had **6507 passed, 25 skipped, one failure**: the exact
active-OpenSpec allowlist in `test_completed_openspec_changes_are_archived_and_baselined`
did not include this new change. The new ID was added while retaining exact-set
equality; both affected documentation/inventory tests passed, then the full run
above passed. No runtime or budget-regression-file change followed the freeze.

Import-inventory source digest:
`903189f4c4aad045af691bbd301e7f90966eac0e9f783a75707a304dab4cfadb`.
Topology remains 176 modules, 962 eager / 133 deferred / 14 typing edges, zero
eager cyclic components and eight deferred components. Physical source size
remains 40468 lines; this correction adds one keyword, not a LOC reduction.
No dependency, lock, schema, version, contract fixture or workflow changes.

## Independent review

A reviewer who authored neither this production correction nor its permanent
tests compared saved and corrected executors on **188** bounded fictional
materials (**128 successes, 60 refusals**): all result fields, exact bytes,
ordered values/nulls, mapping evidence, retention/provenance, receipt calls and
errors matched with ample budgets. Existing caller trace outside final nested
validation matched. Twenty-two lightweight final calls changed from twenty-two
default budget allocations to zero, adding 130 nested caller checkpoints.

Another **11** controlled real-validation cases verified exact remaining work
(13 passes, 12/0 reject), two cumulative projections (26 passes, 25 rejects),
expiry at entry and inside a nested loop, and competing schema/deadline failures.
**Nine** real publication pairs cover CSV/Parquet/PostgreSQL SQL output;
**six** linked-batch/publication pairs confirm caller identity across inputs and
failure before the next input/partial bundle. No intentional accounting change
is reported as old/new trace equality. No result or publication regression was
found; the eighteen permanent tests were independently rerun.

The prior executor author independently reviewed this new keyword/test/docs
change while excluding their own earlier decomposition, and cross-reviewed the
new independent harness. The permanent-test author independently reviewed the
root-authored source/docs, excluding their own tests. Preliminary questions about
competing-failure and saved-executor evidence were resolved by the separate
harness; history and resolution pointers are retained. The documentation allowlist
fix was independently inspected. No introduced findings remain in these scopes.
Earlier copied refactor files are preserved context, not re-reviewed wholesale.

## Limits and remaining gates

This closes the delegation gap on the local candidate only. Earlier decomposition
records accurately describe their saved snapshot. Remote CI/reviewed delivery
remain open; no archive, commit, push, PR, merge, release or public-activation
approval is claimed. No human acceptance, real input execution, operational
receipt or dataset approval occurred. Receipt cases use fictional temporary
fixtures or verifier stubs. Other Python/platform matrices and capacity tests
were not run. Cooperative checks do not imply hard interruption inside existing
uninstrumented schema/privacy operations, CPU or exact peak-memory guarantees.

Complete final content manifests, patches, commands and reviewer evidence are
stored locally under ignored `.shrink/validation-budget/evidence`; the report is
`.shrink/validation-budget/REPORT.md`. Complete-snapshot identities are generated
after documentation freeze and identify local content, not a commit or release.
Ignored evidence is excluded to avoid circular hashes.
