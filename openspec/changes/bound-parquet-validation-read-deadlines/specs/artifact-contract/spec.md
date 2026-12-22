## ADDED Requirements

### Requirement: Standalone Parquet Validation Reads Share the Local Input Deadline

The ordinary local dataset reader SHALL use its existing local input
deadline to open each Parquet file, check its footer, advance and inspect
Arrow batches, and convert each batch to Python rows. Ordinary MCP validation
SHALL retain the original request deadline captured by the reader and check
it before the local deadline. The reader SHALL check before and after native
advancement including exhaustion, and before accepting a converted batch or
a completed Parquet entity. When a checkpoint detects expiry, the reader
SHALL raise the existing sanitized deadline error without returning a partial
dataset. These cooperative checks SHALL NOT restart either deadline,
change the 256-row batching or existing cumulative input limits, or
preempt an operation already in progress.

#### Scenario: An invocation expires during Parquet admission

- **WHEN** the local input deadline is reached before opening a file or
  while reading or checking its footer
- **THEN** the reader rejects before requesting payload batches
- **AND** it produces no validation report

#### Scenario: A batch or exhaustion arrives after the deadline

- **WHEN** an Arrow iterator delivers another batch or reports exhaustion
  after the original local input deadline
- **THEN** the reader refuses before inspecting the late batch or
  accepting the file as complete
- **AND** no partial dataset is returned

#### Scenario: Batch processing completes after the deadline

- **WHEN** Arrow batch inspection or conversion to Python rows completes
  after the deadline
- **THEN** the reader rejects the expired result before starting conversion
  or accepting the converted rows, respectively
- **AND** ordinary CLI validation returns no new report

#### Scenario: An MCP request expires during an ordinary Parquet read

- **GIVEN** MCP validation admits a non-scalable synthetic workspace bundle
- **WHEN** a Parquet batch arrives after the original request deadline but
  before the local input deadline
- **THEN** the reader refuses before inspecting the late batch
- **AND** MCP returns its existing request deadline error without rows
  or a report

#### Scenario: The dataset fits the existing limits and completes on time

- **WHEN** the local reader loads an admitted Parquet dataset on time,
  including a dataset with mixed input formats
- **THEN** row order, types, successful validation reports and the existing
  cumulative row, cell and byte limits are unchanged
