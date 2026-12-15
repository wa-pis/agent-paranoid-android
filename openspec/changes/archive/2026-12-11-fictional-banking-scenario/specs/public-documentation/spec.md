## ADDED Requirements

### Requirement: Runnable fictional banking reconciliation example

The repository SHALL provide a source-free fixed-seed example with accounts and
signed DECIMAL transactions, structured foreign-key and balance rules, and
independent exact reconciliation of saved rows. Documentation SHALL state its
bounded single-currency end-of-period scope and SHALL NOT claim banking
compliance, production capacity or external pilot acceptance.

#### Scenario: Repeatable valid end-of-period balances

- **WHEN** the example runs twice with its fixed specification and seed
- **THEN** each run produces four accounts and 24 transactions with identical CSV bytes
- **AND** each closing balance equals opening balance plus its transaction sum
- **AND** verification returns only counts and reconciliation status

#### Scenario: Damaged saved artifact

- **WHEN** a saved balance, transaction amount, foreign key, unique key or row count is corrupted
- **THEN** independent verification rejects the bundle
- **AND** a repeated generation into an existing directory preserves existing artifacts
