# Reject aliased mutable relational key cells

## Why

The supported package-root `solve_constraints` accepts caller-owned Python row
dictionaries. With an explicit relational scenario, repeated references to one
mutable child dictionary can pass preview reconciliation but diverge during
commit: six child positions sharing one dictionary requested fan-out `(1,2,3)`,
the helper returned that successful observation, and actual committed fan-out
was `(0,6,0)`. Separate child dictionaries satisfy the same declaration.

This is a bounded in-memory solver/allocation integrity defect. Ordinary
generation creates distinct row dictionaries, and mandatory validation rejects
the divergent result before writer publication. Incorrect publication, PII
disclosure and a resource-budget bypass have not been established.

## Change

Reject a repeated projected mutable key-cell identity before changing caller
rows. Identify a cell by the original row dictionary identity and projected
field name, including overlaps across entities. Keep distinct dictionaries with
equal values and shared dictionaries with disjoint projected fields compatible.
Do not silently clone rows or apply a blanket row-identity prohibition.

Add focused allocator/public-solver regressions and retain omitted-scenario,
seed, exact-count, budget and rollback controls. Document the matching
synthetic-generation requirement and development behavior. This is not a
constraint-solver cycle refactor.

## Safety and compatibility

The guard uses in-memory object identity, not source values. All reproduction
and regression inputs are fictional and bounded. Existing generation, privacy,
mandatory writer validation, resource ceilings and rollback remain in force.
No CLI or Python signature, schema, registration, approval, activation, public
fixture, dependency pin, default budget, version or release changes. Independent
exact-head review and remote CI remain delivery gates.
