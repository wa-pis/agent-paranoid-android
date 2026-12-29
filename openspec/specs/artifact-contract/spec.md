# Artifact Contract Specification

## Purpose

Define compatibility and privacy guarantees for public generation bundle
artifacts and validation reports.

## Requirements

### Requirement: Generation Bundle Artifacts Are Stable

The package SHALL maintain reviewed contracts for generation bundle filenames
and the validation report.

#### Scenario: An artifact contract changes

- **GIVEN** the checked-in artifact layout and validation report fixtures
- **WHEN** an artifact is added, removed, renamed, or structurally changed
- **THEN** contract verification fails until compatibility is reviewed
- **AND** fixtures contain metadata only, not generated dataset rows

### Requirement: Cumulative Parquet admission

The local dataset reader SHALL check each Parquet file against the remaining
shared cell and expanded-byte budgets before decoding rows. Cells already
read from CSV and JSON SHALL count toward the shared cell budget.

#### Scenario: Parquet inputs exceed a shared dataset limit

- **WHEN** metadata for the next Parquet file exceeds the remaining cell or expanded-byte budget
- **THEN** the file SHALL be rejected before its row iterator is decoded
- **AND** prior CSV and JSON cells SHALL count toward the same cell budget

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

### Requirement: Scalable CLI Validation Report Publication Shares the Execution Deadline

When standalone validation of a scalable bundle requests a report file, it
SHALL use one existing execution-policy budget for dataset validation and
report publication. The local artifact helper SHALL check expiry before
report destination preflight and SHALL pass the same budget to the existing
JSON serializer and atomic writer. Expiry at a checkpoint SHALL raise the
existing deadline error without admitting a late report as published.
Existing destination checks, overwrite policy and identity-aware rollback
SHALL remain in effect. These checks SHALL NOT reset the budget, change its
work charges, or preempt native work.

#### Scenario: The scalable report is ready after the policy deadline

- **WHEN** validation returns a report after the original deadline
- **THEN** the local artifact helper rejects before report destination preflight
- **AND** it publishes no new report

#### Scenario: JSON report serialization finishes after the deadline

- **WHEN** serializing a scalable validation report finishes after expiry
- **THEN** the writer rejects before staging the serialized report
- **AND** the error omits row values and the report destination

#### Scenario: The final atomic report checkpoint is late

- **WHEN** the original deadline expires during installation of the report
- **THEN** the existing writer rollback removes the late new report or
  restores the previous report after an authorized overwrite, provided the
  writer still owns the installed artifact

#### Scenario: The scalable report is published on time

- **WHEN** validation and report publication finish within the existing budget
- **THEN** the existing report bytes, CLI result and overwrite behavior are
  preserved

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

### Requirement: Ordinary CLI Validation Report Publication Shares the Validation Deadline

When standalone ordinary dataset validation requests a report file, it
SHALL use the same existing invocation `GenerationBudget` for dataset
validation and report publication. This budget SHALL still be created
after ordinary input reading; the input `LocalProfileBudget` SHALL remain
separate. The local artifact helper SHALL check expiry before report
destination preflight and SHALL pass the retained budget to the existing
JSON serializer and atomic writer. Expiry at a checkpoint SHALL raise the
existing deadline error without admitting a late report as published.
Existing filesystem admission, overwrite policy and identity-aware rollback
SHALL remain in effect. These checks SHALL NOT reset the budget, change
its work charges or preempt native work. CLI without a report, MCP,
scalable validation and recovery SHALL retain their existing behavior.

#### Scenario: The ordinary report is ready after the validation deadline

- **WHEN** ordinary dataset validation returns a report after the original invocation deadline
- **THEN** the local artifact helper rejects before report destination preflight
- **AND** it publishes no new report or replacement report

#### Scenario: Ordinary report serialization finishes after the deadline

- **WHEN** serializing the ordinary validation report finishes after the original invocation deadline
- **THEN** the JSON writer rejects before staging the serialized report
- **AND** the error omits row values, previous report contents and the report destination

#### Scenario: The final atomic ordinary report checkpoint is late

- **WHEN** the original invocation deadline expires during report installation and is observed after directory synchronization
- **THEN** the existing writer rollback removes the late new report or restores the previous report after an authorized overwrite, provided the writer still owns the installed artifact
- **AND** cleanup preserves an artifact whose identity has changed

#### Scenario: The ordinary report is published on time

- **WHEN** ordinary validation and report publication finish within the original invocation budget for a CSV, JSON or Parquet bundle
- **THEN** the existing report bytes, CLI result and overwrite behavior are preserved
- **AND** source artifacts remain unchanged

### Requirement: Profile Safety Checks Share the Artifact Workflow Deadline

The CSV profile artifact writer and the profile precheck in the inferred
DatasetSpec artifact workflow SHALL pass their existing invocation budget
into the profile safety scan. The scan SHALL check entry, completion, entity
and field traversal, nested category and masked pattern traversal, and
completion of classifier work before accepting its result. These checkpoints
SHALL NOT charge deterministic rule-work units or restart an allowance.

#### Scenario: An expired scan stops before the next classifier

- **GIVEN** either covered workflow is checking fictional profile metadata
- **WHEN** the original deadline expires during classification
- **THEN** the scan rejects before inspecting another candidate or allowing planning or output
- **AND** the error omits candidate values.

#### Scenario: The final classifier returns after expiry

- **GIVEN** the scan is checking its last candidate
- **WHEN** the original deadline expires in its classifier
- **THEN** the scan refuses the late result, even if it would otherwise finish the scan or report a privacy failure.

#### Scenario: The existing scan has sufficient time

- **WHEN** a caller supplies its original budget and the profile scan finishes on time
- **THEN** existing classification and sanitized privacy diagnostics remain unchanged
- **AND** the scan does not spend rule-work units.

### Requirement: Planner Safety Scans Share the Inference Artifact Deadline

The inferred DatasetSpec artifact workflow SHALL pass its active budget into
the planner. The planner SHALL use that budget for its existing profile
safety scan and its existing constructed-specification safety scan when
reviewed overrides or inference options require that scan. These safety
checks SHALL NOT restart the deadline or charge deterministic rule-work units.
The planner's optional keyword-only budget applies to these scans. Calls
omitting it retain their existing safety policy and timing behavior.

#### Scenario: Either nested safety scan exceeds the deadline

- **GIVEN** artifact inference has reached the planner with its original budget
- **WHEN** a classifier in the nested profile or constructed-specification safety scan completes after expiry
- **THEN** the scan refuses the late result before classifying another candidate
- **AND** the error omits candidate values and no artifact is published.

#### Scenario: The caller has sufficient time for the same inference

- **GIVEN** the same safe profile and inference configuration
- **WHEN** the planner finishes its safety scans within the supplied budget
- **THEN** the existing safety decisions and inferred specification bytes are unchanged
- **AND** any earlier rule-work charges are preserved without new charges from these scans.

### Requirement: Validation Report Publication Retains Explicit Overwrite Permission

When local ordinary or scalable dataset validation requests a report file,
the artifact helper SHALL pass the same explicit overwrite choice through
destination preflight and the existing atomic JSON writer. Without overwrite
permission, publication SHALL refuse an existing destination, including one
created after preflight or at the final installation operation. It SHALL
preserve that competing file's bytes and identity and clean up its own staged
artifacts. Refusal SHALL use the existing sanitized error boundary. Explicit
overwrite SHALL retain the existing replacement and identity-aware rollback
contract. The same original report deadline and work allowances SHALL remain
in effect. These requirements apply to CSV, JSON and Parquet bundles under
both validation policies; input artifacts SHALL remain unchanged.

#### Scenario: Another writer creates the report after preflight

- **WHEN** a competing report is created after successful destination preflight and overwrite was not authorized
- **THEN** publication fails without replacing or deleting that competing file
- **AND** no success result or staged report remains

#### Scenario: Another writer creates the report during serialization

- **WHEN** a competing report is created during JSON report serialization without overwrite authorization
- **THEN** the existing atomic writer refuses publication and preserves the competing bytes and inode
- **AND** the error discloses no row values, report contents or destination path

#### Scenario: A competing report wins the final installation race

- **WHEN** a destination is acquired by another writer after the final userspace check but before report installation without overwrite authorization
- **THEN** the installation operation atomically refuses replacement
- **AND** cleanup removes only the attempted writer's staged artifacts and preserves the competing report

#### Scenario: Overwrite is explicitly authorized

- **WHEN** the caller explicitly authorizes report overwrite and the existing admission and deadline checks permit publication
- **THEN** publication retains the existing replacement behavior and report bytes
- **AND** late publication retains the existing identity-aware rollback behavior

#### Scenario: The report destination remains absent

- **WHEN** validation and report publication finish on time without a competing destination
- **THEN** ordinary and scalable CSV, JSON and Parquet validation retain their report bytes and CLI results
- **AND** no-output validation, MCP publication and recovery retain their existing behavior

### Requirement: Standalone validation reports preserve input artifacts

For ordinary and scalable local dataset validation with a report destination,
the artifact boundary SHALL reject a destination that resolves to, or shares
existing-file identity with, the explicit DatasetSpec, optional external
business-rule file or any existing top-level bundle entry, even with explicit
overwrite. Bundle comparisons SHALL stream under the original report deadline
without resetting it or charging rule-work units. Collision errors SHALL omit
paths and input contents. Rejection SHALL preserve input bytes and identities
and create no staged or final report.

#### Scenario: Explicit overwrite targets an input or its alias

- **GIVEN** a valid fictional ordinary or scalable bundle
- **WHEN** the report targets the spec, data, manifest, existing report or another bundle entry, directly or through a symlink/hardlink alias
- **THEN** validation refuses publication and all input bytes and identities remain unchanged
- **AND** the scalable bundle remains independently verifiable

#### Scenario: External business rules are protected

- **GIVEN** validation using an external business-rule file
- **WHEN** the report aliases that file with explicit overwrite
- **THEN** the existing collision check refuses and preserves the rules and bundle

#### Scenario: A distinct report retains existing behavior

- **GIVEN** a report path that aliases no existing validation input
- **WHEN** validation writes a new report or explicitly overwrites an unrelated external report
- **THEN** report bytes, successful CLI status and existing deadline/publication policy are retained
- **AND** a new ordinary in-folder report remains supported
- **AND** an existing unrelated report is preserved when overwrite is omitted

#### Scenario: Validation returns no local report file

- **WHEN** the local artifact helper is called without a report destination
- **THEN** no report-input inventory is performed and validation retains its original behavior
- **AND** MCP retains its separate workspace-confined publication policy

#### Scenario: An input path cannot be resolved safely on a supported Python

- **GIVEN** a symlink loop that raises a path-bearing resolution error
- **WHEN** report-input admission compares that path
- **THEN** the CLI refuses with a value-free filesystem error and no report is created
- **AND** existing input bytes and identities remain unchanged

### Requirement: Standalone CLI Artifact Publication Retains Explicit Overwrite Permission

Standalone `infer-spec`, `profile-csv`, `profile-example` and its
`profile-csv-folder` alias, `profile-postgres`, `profile-query`,
`discover-relationships` and `export-postgres-sql` SHALL pass the CLI's explicit
overwrite choice through destination admission to the existing atomic file
writer. Without that permission, a destination created after preflight or at
final installation SHALL be preserved with its bytes and identity unchanged.
Refusal SHALL clean the attempted writer's staged files and retain the existing
sanitized CLI error. Explicit overwrite SHALL retain the existing replacement
and budget rollback contract. Existing invocation budgets, privacy checks,
source-access policy, artifact bytes and direct-Python helper defaults SHALL
remain unchanged. This applies to every supported inferred-spec serialization
and both SQL query-profile adapters.

#### Scenario: Another writer creates an artifact after CLI preflight

- **WHEN** another writer creates a destination after successful CLI preflight without overwrite permission
- **THEN** publication fails without changing the competing bytes or inode
- **AND** no success response or staged artifact remains

#### Scenario: Another writer wins the final installation race

- **WHEN** another writer acquires the destination after the last userspace check but before installation without overwrite permission
- **THEN** the installation operation atomically refuses replacement
- **AND** cleanup preserves the competing file and removes only the attempted writer's staging

#### Scenario: Overwrite was explicitly authorized

- **WHEN** the caller supplies `--overwrite` and existing admission and budget checks allow publication
- **THEN** replacement retains the artifact bytes produced by uncontended execution
- **AND** the existing identity-aware deadline rollback remains in effect

#### Scenario: An uncontended destination remains absent

- **WHEN** publication completes within its original limits without a competing destination
- **THEN** successful results and complete artifact bytes are retained across the supported commands, formats, aliases and adapters
- **AND** distinct input artifacts remain unchanged

#### Scenario: Internal Python helpers omit overwrite

- **WHEN** an existing direct Python caller omits overwrite on a CSV/folder profile helper or the SQL file exporter
- **THEN** the previous replacement default remains compatible
- **AND** MCP, Parquet profiling, validation and generation bundles retain their existing policies
