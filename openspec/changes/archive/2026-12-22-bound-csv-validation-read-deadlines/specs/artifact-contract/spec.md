## ADDED Requirements

### Requirement: Ordinary CSV Validation Reads Share the Local Input Deadline

For ordinary dataset validation, CSV input SHALL use the same local input
deadline as dataset inventory across all files. The reader SHALL check expiry
during encoding, open, sampling, dialect and header admission, before and
after row advancement including exhaustion, and after row conversion before
admission. A captured MCP request deadline SHALL take precedence. At expiry
the reader SHALL abort without returning a partial dataset or publishing a
validation report. The deadline error SHALL omit row values and paths.
Sufficient time SHALL preserve existing format, scalar decoding, cumulative
limits and validation behavior. These cooperative checks do not preempt a
filesystem or parser operation.

#### Scenario: CSV admission expires

- **WHEN** encoding detection or header preparation reaches the deadline
- **THEN** the reader rejects before it accepts any CSV row

#### Scenario: CSV row work returns after the deadline

- **WHEN** row advancement, exhaustion or row conversion reaches the deadline
- **THEN** the reader rejects before returning the dataset
- **AND** standalone validation does not create or overwrite a report

#### Scenario: Several CSV files use one deadline

- **WHEN** work in an earlier CSV file uses part of the local allowance
- **THEN** a later CSV file can use only the remaining time

#### Scenario: The captured MCP request deadline expires during CSV reading

- **WHEN** the request expires during a CSV read while the local budget still has time
- **THEN** the reader stops before the next row or validation phase
- **AND** MCP returns the existing request limit error without publishing a report

#### Scenario: Ordinary CSV validation completes in time

- **WHEN** CSV input is within its existing limits and deadline
- **THEN** the reader preserves decoded rows and validation results
