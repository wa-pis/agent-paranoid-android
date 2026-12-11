## Implementation

- [x] Inventory existing evidence and identify checkout/version mismatch.
- [x] Publish discoverable performance methodology and scale limitations.
- [x] Extend the fictional example to customers/orders/order_items.
- [x] Verify saved-row rules independently and reject a corrupted formula result.
- [x] Link the example and performance evidence from README and navigation.
- [x] Prepare external-review scope and pilot scorecard.
- [x] Diagnose Git footprint without rewriting history.
- [x] Run repeated public CSV smoke with artifact audits and same-engine hashes.

## Follow-up requiring additional evidence

- [x] Design bounded 1M/10M and relational experiments in `bounded-capacity-evidence`; original harness retains its 750k defaults.
- [x] Measure worker-count scaling under the same checks and workload; see `bounded-capacity-evidence`.
- [ ] Obtain an independent security review of a fixed revision.
- [ ] Run a participant pilot against an actual target ETL task and publish approved summaries.
- [x] Record the historical checkout's seven-day artifact policy without deleting downloads or rewriting refs; current main's mike/90-day policy is retained separately.

## Local ETL handoff

- [x] Add an in-memory SQLite rehearsal with explicit three-table target constraints.
- [x] Check valid imports and four invalid target mutations without exposing values.
- [x] Verify corrupted-input CLI failures, lint/type checks and documentation.
- [x] Record the source/evidence fingerprint inventory and security-scan launch limitation.

## Main-based review preparation (2026-12-09)

- [x] Preserve the old measured branch and select feedback changes onto main 1.8.1.
- [x] Close historical CI repair using the four successful fcd2790b workflow runs.
- [x] Keep production modules, version metadata, lock and workflows from main.
- [x] Publish review order, proposed 1.8.2rc1 gates and explicit external evidence gaps.
- [x] Verify the refreshed inventory and local release gate.

New branch PR checks must pass on the reviewed head; the draft pull request
records their current status. Exact-SHA reviewer approval and candidate
publication remain separate release gates.
