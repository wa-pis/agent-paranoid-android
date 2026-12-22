# Safe CSV Profiling Specification

## Purpose

Convert CSV files and CSV folders into safe profile metadata that can drive
synthetic generation without exposing source rows or raw sensitive values.

## Requirements

### Requirement: Profile Metadata Only

CSV profiling SHALL produce metadata, aggregates, distributions, ranges, null
ratios, type hints, relationship candidates, and masked patterns instead of raw
source rows.

#### Scenario: Sensitive values are profiled

- **GIVEN** a CSV contains email, phone, name, address, token, credential, or
  identifier-like columns
- **WHEN** the profiler creates a profile
- **THEN** raw sensitive values are not written to profile artifacts
- **AND** the profile may include only masked patterns or synthetic examples for
  those fields

#### Scenario: Non-sensitive categorical values are profiled

- **GIVEN** a non-sensitive field has a small enum-like distribution
- **WHEN** the profiler creates a profile
- **THEN** the profile may include bounded value counts for generation guidance
- **AND** rare free-text values are not treated as safe examples by default

### Requirement: CSV Structure Detection

CSV profiling SHALL detect practical CSV structure before reading records.

#### Scenario: CSV has a delimiter and header

- **GIVEN** a CSV uses comma, semicolon, tab, or pipe delimiters
- **WHEN** the profiler reads the file
- **THEN** it detects the dialect where practical
- **AND** it rejects missing, blank, or duplicate headers

#### Scenario: CSV has mixed encodings

- **GIVEN** a CSV is encoded as UTF-8, UTF-8 with BOM, or another supported
  fallback encoding
- **WHEN** the profiler reads the file
- **THEN** it selects a readable encoding
- **AND** profile artifacts record safe metadata rather than raw file content

### Requirement: Streaming First

CSV folder profiling SHALL process large files without requiring all source rows
to be held in memory.

#### Scenario: Large folder is profiled

- **GIVEN** a folder contains multiple CSV tables
- **WHEN** the profiler builds a dataset profile
- **THEN** schema, null ratios, distinct estimates, type hints, and safe
  distributions are computed in a streaming pass
- **AND** row-level rule mining uses a bounded sample controlled by
  `--rule-sample-rows`

### Requirement: Safe Cache Contents

Profile caches SHALL contain only safe profile metadata.

#### Scenario: Cached profile is reused

- **GIVEN** a CSV folder profile cache exists for matching file names, sizes,
  modification times, and rule sample settings
- **WHEN** the profiler reuses the cache
- **THEN** the cache contains no source rows or raw PII
- **AND** stale or incomplete cache entries are treated as misses

### Requirement: Bounded Parquet Distinctness Evidence

Parquet profiling SHALL reuse its bounded scalar sensitivity scan to compute
non-null distinctness evidence, retaining at most 10,000 private SHA-256 scalar
digests per column. Digests and source values SHALL NOT appear in artifacts,
provider summaries, diagnostics or audit output. Existing input, cell, expanded
byte and deadline limits SHALL continue to apply to the complete scan.

#### Scenario: Complete supported scalar evidence fits the cap
- **WHEN** every row is inspected and the distinct digest set fits the cap
- **THEN** unique_ratio is the distinct count divided by inspected non-null count
- **AND** unique_ratio_kind is exact, with zero for an empty non-null population

#### Scenario: Distinctness exceeds the cap
- **WHEN** a further distinct scalar is encountered beyond the cap
- **THEN** the retained distinct count yields only a lower_bound ratio
- **AND** it does not certify a primary key, pool size or relationship

#### Scenario: Distinct scalar equality is unsupported
- **WHEN** a column contains binary, composite or nonfinite numeric values
- **THEN** its distinctness remains unknown rather than measured zero

#### Scenario: Null statistics are absent or malformed
- **WHEN** row-group null statistics are incomplete, inconsistent or invalid
- **THEN** null_ratio remains unknown and automatic spec inference rejects it
- **AND** independently inspected distinctness does not fabricate null statistics

#### Scenario: Input inspection is incomplete
- **WHEN** inspection fails a budget or observed row count differs from metadata
- **THEN** no trusted partial profile is returned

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

### Requirement: CLI Parquet Profile Finalization Uses the Original Local Deadline

The local `profile-parquet` command SHALL carry one profiling deadline
from before command preflight through the adapter, completed-profile safety
checks, JSON serialization and atomic artifact commit. These phases SHALL
use the existing local profiling limit without restarting the timer and
SHALL stop at the next checkpoint after expiry with the existing local
profiling deadline error if recovery succeeds. Publication SHALL require
`--overwrite` to replace a destination and SHALL limit rollback to the
file installed by this invocation. These are cooperative checkpoints and
do not preempt an operation already in progress.

#### Scenario: The adapter or a profile safety operation completes after expiry

- **WHEN** the Parquet adapter or a completed-profile safety operation
  finishes after the deadline
- **THEN** the CLI refuses before starting the next safety operation or
  serializing the profile
- **AND** it publishes no profile and does not expose source values

#### Scenario: Serialization or staged-file sync completes after expiry

- **WHEN** the deadline expires during profile JSON serialization or
  staged-file sync
- **THEN** the CLI fails before installing a profile
- **AND** an absent destination stays absent and an existing destination
  stays unchanged

#### Scenario: Directory sync after installing the profile completes after expiry

- **WHEN** the CLI detects expiry after syncing the destination directory
- **THEN** it removes its newly installed profile or restores the previous
  destination if the invocation still owns the installed file
- **AND** it cleans up temporary files and returns a deadline failure after
  successful rollback

#### Scenario: A competing destination is detected

- **WHEN** a competing file appears at publication without `--overwrite`
  or a competing replacement is detected during rollback
- **THEN** the CLI leaves the competing file in place and does not report
  success

#### Scenario: A profile completes on time

- **WHEN** the CLI finishes within the existing limits
- **THEN** the saved JSON bytes and the successful CLI summary are
  unchanged
- **AND** the source remains unchanged and its rows are not retained

### Requirement: Bounded Local Category Validation Work

Local category validation SHALL verify field eligibility and positive integer
limits before consuming values. It SHALL retain no more than the configured
category ceiling and reject upon the next item without exhausting an iterable.
Existing sensitivity, uniqueness, scalar, length and free-text rules SHALL apply.

#### Scenario: Too many candidate values are supplied
- **WHEN** the iterable yields a value beyond the configured ceiling
- **THEN** validation rejects without reading further values or truncating a trusted category set
- **AND** the error does not contain source values

#### Scenario: An invalid field or untyped limit is supplied
- **WHEN** field eligibility or the positive-integer limit contract fails
- **THEN** validation rejects before category-value iteration

### Requirement: Reviewed CSV Numeric Replacement

CSV profiling SHALL retain phone sensitivity, masking and source-free metadata
when numeric text resembles a phone. An optional typed `numeric_storage_type`
SHALL describe integer or finite floating storage only when every inspected
non-null value satisfies it; no majority vote or source extrema SHALL authorize
a synthetic numeric replacement.

`infer-spec --decimal-fields` SHALL accept independently authored synthetic
`numeric_measure` DECIMAL ranges for eligible CSV fields. Protected names,
identifiers, primary-key candidates and relationship endpoints SHALL reject.
The declaration SHALL match the field name and use a validated finite bounded
`decimal_range`; it SHALL NOT alter the source profile or authorize copied rows.
Declared SQL/Parquet DECIMAL precision/scale checks SHALL remain unchanged.

#### Scenario: A reviewed measure resembles a phone
- **GIVEN** numeric phone-like text with complete finite storage evidence
- **WHEN** a matching reviewed synthetic numeric_measure range is supplied
- **THEN** the generated spec uses that range and the source profile stays sensitive
- **AND** the profile, provider request and diagnostics contain no source numeric values

#### Scenario: Late sensitive or malformed content
- **WHEN** an otherwise numeric column includes a formatted phone, secret, nonfinite or nonnumeric outlier
- **THEN** incomplete numeric storage evidence does not permit replacement
- **AND** sensitive names and identifiers cannot be overridden by a declaration

#### Scenario: Old ambiguous profile and saved approval
- **WHEN** an old ambiguous profile lacks numeric storage evidence
- **THEN** replacement requires new profiling and folder cache formats before 8 are recomputed
- **AND** changed evidence or synthetic bounds changes the relevant fingerprint and requires new review
- **AND** absent evidence remains omitted so unaffected old profile fingerprints are stable

### Requirement: RC3 feedback contract
The CLI SHALL expose profile-parquet for bounded safe metadata profiling and subsequent infer-spec. Source rows SHALL not be retained.

#### Scenario: Deterministic enforcement
- **WHEN** the corresponding CLI or direct service is invoked
- **THEN** the contract is enforced before publication and tested with fictional inputs
