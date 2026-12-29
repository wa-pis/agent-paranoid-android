## ADDED Requirements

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
