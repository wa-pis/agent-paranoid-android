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
