# Tasks

- [x] Trace scenario/solver ownership, supported Python exports and existing count, seed, privacy, budget and rollback guards on fetched main.
- [x] Reproduce aliased key-cell preview/commit divergence with bounded fictional rows; confirm distinct-row compatibility and mandatory validation rejection.
- [x] Add the scoped synthetic-generation delta, matching baseline requirement, development contract note and source-bound investigation checkpoint.
- [x] Reject repeated projected mutable key-cell identity before mutation while retaining distinct equal-value rows, disjoint projected fields and omitted-scenario behavior.
- [x] Add ten allocator/public-solver cases: four same-entity/cross-entity alias rejections and six compatibility controls; retain and run existing shared-budget and rollback checks.
- [x] Complete applicable focused generation, contract, documentation, inventory and OpenSpec checks; record source-bound results.
- [ ] Complete independent review of the exact final SHA and remote CI.
- [ ] Complete delivery after review and checks; retain draft status and await separate user merge authorization.

## Investigation evidence

Fetched main: `03763875c7754a0a974dc717f196297da2d58bf8`. Investigation source
`d32d774ece4e424e68e234d572f1c231861af272` has the same solver/scenario modules.
The in-memory fixture contains three fictional parent dictionaries and six child
positions, explicit fan-out `(1,2,3)`, seed 7 and a one-second GenerationBudget.
Six separate child dictionaries reconciled successfully. Six references to one
child dictionary returned successful preview evidence but committed fan-out
`(0,6,0)`. Mandatory generated-data validation rejected that committed result.

Frozen `public-python-api.json`, package exports and the stability map identify
`solve_constraints` as supported; an identity check confirmed the root export is
the examined function. This does not establish incorrect ordinary generation or
writer publication. No provider, database, source rows, output destination,
approval, activation or resource-limit increase was used. Final implementation
SHA, new regression results, independent review and CI belong to its own draft PR.

## Implementation validation checkpoint

The final 25-case execution file against the original allocator produced four
failures and 21 passes. Its four alias rejections fail before the correction;
the six new compatibility controls retain supported behavior. The corrected file
is included in 107 passing focused solver/validator, scenario, deterministic-rule
budget and public-contract tests. Existing shared-budget and rollback controls
were retained and run rather than added again.

Documentation, activation-patch/boundary and inventory checks: 85 passed. Ruff
on `src` and `tests`, mypy (177 files), compileall, strict MkDocs, all 37 strict
OpenSpec validations and diff checks passed. This checkpoint makes no final
full-suite or exact-SHA approval claim. The draft PR records final validation,
independent review and remote CI separately; merging requires user authorization.
