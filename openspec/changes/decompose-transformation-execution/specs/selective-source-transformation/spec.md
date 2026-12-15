## ADDED Requirements

### Requirement: Transformation execution decomposition compatibility

Internal decomposition of transformation execution SHALL preserve existing exact
snapshot and receipt verification, classification/evidence and referenced mapping
and generation-policy byte binding, complete cumulative input/review accounting,
I/O admission order, per-row/cell invocation budgets, output-byte admission, final
validation, value-free failures and identity-limited publication cleanup. It SHALL
preserve supported action and source-format semantics, row order/cardinality,
logical nulls, mapped-cell evidence and executed-origin counts. Private helpers
SHALL NOT reopen source paths, reset budgets, issue approval receipts, register
new execution authority or route mixed-origin output through source-free generation.

#### Scenario: Changed reviewed bytes still reject before execution

- **GIVEN** a bounded fictional snapshot and a receipt for its reviewed preservation inputs
- **WHEN** source, classification/evidence, policy, review, mapping or referenced generation-policy bytes differ
- **THEN** the decomposed executor rejects the stale request or receipt before transformation row execution or publication
- **AND** the error contains no source or mapping literal and earlier approval grants no new authority.

#### Scenario: Private helpers preserve ordered admission and shared limits

- **GIVEN** a fictional request with competing invalid conditions or a finite invocation/output limit
- **WHEN** execution passes through private preparation and row helpers
- **THEN** the existing first rejection and safe error category remain unchanged
- **AND** complete snapshot totals and row/cell/output work remain cumulative across helpers without an earlier I/O operation or automatic limit increase.

#### Scenario: Typed row and action results remain equivalent

- **GIVEN** an admitted fictional snapshot with supported typed mappings, explicit fallbacks, nulls and seeded synthesis
- **WHEN** the executor is decomposed into private responsibilities
- **THEN** output bytes, ordered logical values, row cardinality, mapped-cell masks and retention/provenance results match the existing execution contract
- **AND** explicit mapped permutations retain their existing contract, preservation retains its independent receipt gates, and private actions remain unavailable through registered surfaces.

#### Scenario: Late failure preserves publication and cleanup guarantees

- **GIVEN** a fictional execution reaching final validation or staged publication
- **WHEN** validation, output admission, cancellation or publication fails
- **THEN** no partial result is returned as success and rollback removes only identities owned by that invocation
- **AND** pre-existing or replaced destinations remain untouched, unverifiable cleanup retains its distinct sanitized error, and transport responses disclose no rows.
