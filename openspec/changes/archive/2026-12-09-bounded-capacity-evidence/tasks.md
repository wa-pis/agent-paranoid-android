## Local work

- [x] Record experiment protocol and finite budgets before measurement.
- [x] Reuse public worker/instrumentation/audit with explicit worker and row policy.
- [x] Add early row-budget rejection, sampled RSS stop, failure retention and source hashes.
- [x] Pass focused regressions and harness smoke.
- [x] Run the fixed 100k/1M/10M schedule and retain all outcomes.
- [x] Publish results with within-engine hashes, memory costs and limitations.

## Relational measurement

- [x] Add a separate small serial three-table experiment, retaining rule callbacks and independent saved-row checks.
- [x] Verify the relational harness with synthetic smoke and failure-retention tests.
- [x] Run two repeats at 1k/10k rows per entity after capacity measurements finish.
- [x] Publish separate generation/preparation/audit timings and serial RSS interpretation.

## Explicit 10M follow-up

- [x] Preserve the first measured driver and declare the 10M streaming-only protocol.
- [x] Add an explicit opt-in row budget while retaining 1M experiment defaults and production defaults.
- [x] Verify budget forwarding and focused regressions.
- [x] Run two bounded 10M/four-worker attempts, retaining failures as well as successes.
- [x] Update public results with actual outcomes and limits.

## Final verification

- [x] Pass the full suite/coverage gate after the OpenSpec documentation correction and final harness changes.
- [x] Pass focused lint/type checks, strict documentation and both OpenSpec validations.


## Current-source roadmap follow-up (2026-12-09)

- [x] Run bounded public CSV and relational harness smoke on clean `bac0a6064`.
- [x] Retain source hashes, outcomes, admission failure and measurement limits in `docs/operations/performance.md`; historical experiments remain unchanged.
