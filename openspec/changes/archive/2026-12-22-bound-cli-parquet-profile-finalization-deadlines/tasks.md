## 1. Baseline and contract

- [x] Reproduce expired CLI finalization on exact merged #783 with bounded
  fictional inputs and record the results.
- [x] Specify an additive CLI requirement, preserving the separate Parquet
  adapter and MCP contracts.

## 2. Implementation

- [x] Carry one local deadline through CLI preflight, the adapter, safety,
  serialization and atomic profile publication.
- [x] Preserve timely artifacts and summaries, overwrite authorization,
  identity-scoped rollback and the existing typed deadline failure.

## 3. Verification and delivery

- [x] Run fictional CLI regressions for phase boundaries, rollback, output
  conflicts and timely behavior, plus related adapter and MCP checks.
- [x] Complete independent local review.
- [x] Complete repository checks.
- [ ] Confirm reviewed delivery and baseline reconciliation.
