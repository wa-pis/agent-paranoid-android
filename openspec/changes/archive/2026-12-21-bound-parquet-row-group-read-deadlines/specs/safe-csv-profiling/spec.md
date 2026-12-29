## ADDED Requirements

### Requirement: Parquet Profiling Checks Its Deadline Before Row-Group and Batch Reads

The shared Parquet profiler SHALL apply its existing local deadline and
any captured MCP request deadline before requesting each row group's
payload and before advancing a native batch iterator. Each iterator SHALL
request only the current row group and yield batches of at most 256 rows.
The profiler SHALL check after the native advance, including exhaustion,
before inspecting a yielded batch or proceeding to a later group.
The footer expanded-size walk and per-field null-statistics walk SHALL
check that same budget between group and column or statistics operations
and before accepting their results. Checks SHALL NOT reset or replace
any profiling deadline or cumulative work limit. These are cooperative
boundaries; a running native operation is not preempted.

#### Scenario: An invocation expires before selecting a row group or pulling a batch

- **GIVEN** a bounded fictional Parquet file with several row groups
- **WHEN** a deadline expires before opening the first or a later group,
  or before pulling another batch in the current group
- **THEN** the profiler refuses before requesting that group or batch
- **AND** it returns no partial profile and uses the existing deadline error

#### Scenario: A native batch advance completes after expiry

- **WHEN** Arrow returns a batch or reports exhaustion after a deadline
- **THEN** the profiler refuses before inspecting that batch or opening
  the next group
- **AND** the calling interfaces publish no profile after the adapter fails

#### Scenario: A footer size or null-statistics operation finishes after expiry

- **WHEN** a metadata operation reaches a checkpoint after the deadline
- **THEN** the profiler refuses before visiting the next chunk or group
  or accepting a complete or unknown result
- **AND** expiry in the footer size check prevents any payload decode

#### Scenario: All groups fit the existing limits and complete on time

- **WHEN** a multi-group file is admitted by both scans and completes
  within the limits
- **THEN** the resulting source-free profile bytes, sensitivity,
  distinctness and unknown evidence match the earlier profile
- **AND** logical cells and decoded bytes, including dictionary expansion,
  remain cumulative across groups under the existing limits
