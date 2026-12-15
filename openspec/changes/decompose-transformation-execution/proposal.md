# Decompose transformation execution without changing authority

## Why

At fetched main `6b20ab6c1efe5fac495e15262673e87275086e1b`,
`io/transformation_execute.py:_replace_csv_snapshot` spans 382 lines. It combines
canonical snapshot revalidation, action compilation and receipt admission, typed
row execution, output accounting and final result validation. Small changes must
currently be reviewed across all of these safety responsibilities.

## Change

Decompose execution into private typed preparation, row execution and final-result
helpers within the existing execution owner. Preserve the public
single-input wrapper, private batch handoff, first-error ordering, exact bytes,
shared budgets and result contract. Define characterization and differential
coverage before moving code. The proposed compatibility requirement supplements
the existing selective transformation contract; it changes no action semantics.

The local uncommitted candidate now separates preparation, row execution and
finalization inside the existing module. Seventeen characterization cases passed
on the unchanged executor before movement and pass after extraction. Full local
checks and independent review are recorded in [local verification](local-verification.md).
Remote CI and delivery remain open; local implementation is not public activation
or dataset authorization.
See [design](design.md) and the [characterization plan](../../../docs/development/transformation-execution-refactor-plan.md).

## Safety and scope

Retain ADR-0021/0024/0029, complete snapshot totals, classification and mapping
binding, receipt verification before transformation rows, per-row/cell work checks,
output caps, final validation and value-free failures. Publication and identity
cleanup remain in `io/transformation_publish.py`; integration coverage must
verify their behavior across the changed executor.

No registration, policy baseline, supported actions/routes, receipt format,
limits, database access, source-free generation, transport disclosure or release
contract changes. Private `derive` stays private. No real inputs or dataset
execution are authorized; agents/MCP gain no receipt-issuing authority. Existing
registered consumers remain registered. This proposal is not activation evidence.
