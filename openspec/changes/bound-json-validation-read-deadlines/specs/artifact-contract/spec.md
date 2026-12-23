## ADDED Requirements

### Requirement: Ordinary JSON Validation Reads Share the Local Input Deadline

For ordinary dataset validation, JSON input SHALL use the same local input
deadline as dataset inventory across all files. The reader SHALL check
around bounded text reading, during the structural depth scan, before and
after native JSON parsing, and through nested row inspection before admitting
rows. A captured MCP request deadline SHALL take precedence. At expiry the
reader SHALL reject before returning a dataset or publishing a validation
report. The deadline error SHALL omit row values and paths.
On-time parsing, non-array handling and cumulative limits SHALL be preserved.
Checks are cooperative and do not interrupt a filesystem or parser call.

#### Scenario: The bounded JSON text read finishes after the deadline

- **WHEN** reading an ordinary JSON file returns after expiry
- **THEN** the reader rejects before starting JSON parsing

#### Scenario: JSON parsing reaches the deadline

- **WHEN** the structural scan or the native decoder reaches the deadline
- **THEN** the reader stops before the next phase, including for non-array input

#### Scenario: Nested values are being inspected at expiry

- **WHEN** the original deadline expires while checking JSON rows or values
- **THEN** the reader rejects before proceeding with additional data
- **AND** standalone validation does not create or overwrite a report

#### Scenario: JSON files share one input deadline

- **WHEN** reading an earlier file consumes part of the local allowance
- **THEN** later JSON reads have only the remaining time

#### Scenario: A captured MCP request expires during JSON decoding

- **WHEN** the request deadline expires during decoding while the local allowance still has time
- **THEN** MCP returns the existing request limit error before inspecting rows
- **AND** no report is published

#### Scenario: JSON reading and inspection complete on time

- **WHEN** JSON input fits its existing limits and deadline
- **THEN** decoded values, scalar cell accounting and validation results remain unchanged
