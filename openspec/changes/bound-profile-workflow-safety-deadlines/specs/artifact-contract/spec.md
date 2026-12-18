## ADDED Requirements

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
