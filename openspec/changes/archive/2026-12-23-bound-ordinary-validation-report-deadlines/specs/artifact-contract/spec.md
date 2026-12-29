## ADDED Requirements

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
