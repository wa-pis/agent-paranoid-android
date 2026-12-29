## 1. Baseline and contract

- [x] Reproduce the ordinary CLI report deadline gap on exact main `be2ae374cee7a3f179310681f8b07725ec9bddc9` with fictional CSV, JSON and Parquet inputs.
- [x] Specify one original validation budget through optional report publication while retaining separate input-budget ownership.

## 2. Implementation

- [x] Retain the ordinary invocation budget after input reading and pass it to the existing report preflight and JSON atomic writer.
- [x] Add regression coverage for validation-return, serialization and post-install expiry, new and overwritten reports, and timely byte compatibility across CSV, JSON and Parquet.
- [x] Confirm unchanged no-output CLI, MCP, scalable validation and recovery behavior without changing overwrite or rollback policy.

## 3. Verification and delivery

- [x] Run focused regressions and the applicable static, documentation and OpenSpec checks; record actual results.
- [x] Complete independent review and resolve any findings.
- [ ] Confirm reviewed delivery and baseline reconciliation.
