## ADDED Requirements

### Requirement: Scalable Parquet Validation Reads Share the Execution Deadline

Parquet revalidation of a bundle with a scalable execution policy SHALL use
the existing validation budget. The reader SHALL check it before opening
the input, after reading the Parquet schema, before and after each native
batch advance including exhaustion, and after converting a batch before
yielding its rows. A captured MCP request deadline SHALL retain precedence
over the execution-policy deadline. A checkpoint that detects expiry SHALL
raise the existing limit error and SHALL NOT admit a late result to
validation. These cooperative checks SHALL NOT reset either deadline,
charge rule-work units, change the selected batch size, or preempt native work.

#### Scenario: The scalable Parquet input is late during admission

- **WHEN** the execution deadline has expired before opening the input or
  the file or schema becomes available after expiry
- **THEN** the reader stops before beginning payload reads
- **AND** no new validation report is published

#### Scenario: Arrow returns a late batch or reports late exhaustion

- **WHEN** advancing the native iterator returns a batch or reports
  exhaustion after the original deadline
- **THEN** the reader rejects before converting a late batch or accepting
  the input as complete

#### Scenario: A batch is converted after the deadline

- **WHEN** conversion to Python rows completes after the deadline
- **THEN** none of that batch's rows are yielded to validation
- **AND** the error omits row values

#### Scenario: The captured MCP request expires during scalable Parquet reading

- **GIVEN** MCP validation admits a scalable synthetic workspace bundle
- **WHEN** a Parquet batch arrives at or after the request deadline but
  before the execution-policy deadline
- **THEN** MCP returns its existing request deadline error without rows
  or a new report

#### Scenario: Scalable Parquet validation completes within its limits

- **WHEN** a valid bundle reads and validates on time
- **THEN** batch sizing, row order, validation reports, existing integrity
  checks and cumulative policy limits remain unchanged
