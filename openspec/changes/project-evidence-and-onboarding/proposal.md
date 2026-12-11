# Change: Consolidate product evidence and relational onboarding

## Why

External feedback recommends reproducible performance evidence, a complete
relational first-run example, independent review and a measured product pilot.
Existing experiments and guides cover parts of this but are hard to discover.
The reviewed external version differs from this dirty development checkout;
release readiness must not be inferred from local results.

## What Changes

- Publish an evidence register with historical snapshot boundaries and explicit
  unmeasured scale; retain runtime limits and existing benchmark drivers.
- Extend the fictional customer/order example with order items and a formula;
  independently validate decoded saved rows and reject a broken line total.
- Link the workflow/evidence from README and navigation.
- Prepare a bounded external security review and a measurable pilot scorecard.
- Record repository-history footprint separately from package size.

No CLI, MCP, Python API, artifact schema, generation algorithm, runtime budget
or privacy-policy change is proposed. Example outputs gain a third CSV and its
normal inferred specification/manifest entries. No external pilot or independent
audit is claimed.

## Impact

Documentation, fictional example inputs/rules and its existing regression test.
No new dependency, source-row access or external service is needed. The smoke
report records four fresh-process public CSV runs at 1,000 rows, not capacity
measurements. Million/ten-million-row experiments need a separate bounded design.

The later bounded 100k/1M/10M and relational measurements are tracked separately
in `bounded-capacity-evidence`, with their own protocols and raw reports.

## ETL Rehearsal And Review Handoff Follow-up

The local pilot preparation now includes an explicit in-memory SQLite target,
parameterized insertion of generated fictional rows, target constraints and
four rejected invalid mutations. It is a fixture-specific rehearsal, not a
new database adapter or participant pilot. Existing example generation and
public runtime contracts remain unchanged.

A hash-only handoff inventory identifies selected files in the dirty checkout.
The native security scan refused launch because the checkout did not match its
recorded scan history. No scan findings or security coverage are claimed; the
guard was not bypassed and independent review remains pending.
