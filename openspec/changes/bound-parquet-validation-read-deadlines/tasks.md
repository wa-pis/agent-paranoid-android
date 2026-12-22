## 1. Baseline and contract

- [x] Verify the local reader call path on exact merged #785 and keep other
  readers outside this change.
- [x] Specify an additive artifact requirement that retains the existing
  Parquet admission limits.

## 2. Implementation

- [x] Enforce the original reader deadline before the next Parquet phase
  and before accepting a late result.
- [x] Test cooperative phase boundaries, mixed-format parity, and
  validation report behavior using fictional inputs.

## 3. Verification and delivery

- [x] Complete local checks and independent review.
- [ ] Confirm reviewed delivery and baseline reconciliation.
