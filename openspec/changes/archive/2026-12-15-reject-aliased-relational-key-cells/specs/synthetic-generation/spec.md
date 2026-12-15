## ADDED Requirements

### Requirement: Relational scenario projected key-cell identity

Explicit relational scenario allocation SHALL reject repeated projected mutable
key-cell identity before changing caller-owned row values. A projected key cell
SHALL be identified by its original row dictionary identity and projected field
name, including overlaps across entities. Distinct dictionaries with equal values
and shared dictionaries with disjoint projected fields SHALL retain their
existing supported behavior. The guard SHALL use the existing invocation budget
and bounded key preview; rejection SHALL leave original rows unchanged. Existing
seeded allocation, exact quotas, privacy, mandatory validation and rollback
SHALL remain enforced. Omitted scenarios SHALL retain legacy solver behavior.

#### Scenario: Repeated mutable child key cell

- **GIVEN** multiple child positions reference one dictionary and project the same relationship key field
- **WHEN** an explicit scenario prepares the generated key preview
- **THEN** allocation rejects before changing any original key
- **AND** no successful scenario observation is returned for the uncommitted allocation.

#### Scenario: Key-cell identity overlaps across entities

- **GIVEN** the same dictionary and projected key field occur in two entity snapshots
- **WHEN** an explicit scenario prepares the generated key preview
- **THEN** the repeated cell is rejected even though the entity names differ
- **AND** both original snapshots remain unchanged.

#### Scenario: Distinct equal-value dictionaries

- **GIVEN** separate row dictionaries contain equal initial relationship key values
- **WHEN** an otherwise supported explicit scenario allocates them
- **THEN** equality alone does not trigger the identity guard
- **AND** the existing exact quotas and deterministic seeded allocation remain enforced.

#### Scenario: Shared dictionary has disjoint projected fields

- **GIVEN** one dictionary is shared across entity snapshots whose projected key field sets do not overlap
- **WHEN** an otherwise supported explicit scenario allocates those cells
- **THEN** sharing the dictionary alone does not trigger rejection
- **AND** existing reconciliation still checks the resulting allocation.

#### Scenario: Original allowance expires during allocation

- **GIVEN** an explicit scenario uses the caller's finite invocation budget
- **WHEN** the allowance expires during preview or commit
- **THEN** allocation fails under that same budget and original keys remain unchanged or are rolled back
- **AND** cleanup does not restart the allowance or weaken existing validation.
