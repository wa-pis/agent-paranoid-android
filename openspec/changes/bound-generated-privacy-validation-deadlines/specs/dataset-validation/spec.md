## ADDED Requirements

### Requirement: Generated-row privacy traversal shares the invocation deadline

Generated-row privacy validation SHALL reuse the invocation budget from dataset
reports, mandatory generated-data validation and PostgreSQL SQL rendering. It
SHALL check the cooperative deadline at entry, completion, field-policy
preparation, entity/row/cell traversal and early failure returns, including
nullable, native-numeric, numeric-text, identifier and DECIMAL paths. Omitted
internal budgets SHALL receive a bounded default. Privacy checks SHALL NOT
charge or reset native/business-rule evaluation units. Sufficient-budget
privacy decisions, error order, inputs and seeded results SHALL remain unchanged.
This does not promise hard CPU/RSS preemption or cover normalization/spec-safety
loops.

#### Scenario: Mixed or negative generation has disabled reports

- **WHEN** the caller deadline expires during mandatory row privacy validation
- **THEN** generation raises the existing generation-limit error at the next checkpoint before returning rows
- **AND** optional report settings cannot bypass the deadline

#### Scenario: Time expires at a continuation or failure boundary

- **WHEN** privacy traversal reaches a null, numeric-text, identifier, DECIMAL or failure-return path after expiry
- **THEN** the next cooperative checkpoint rejects without returning a privacy result
- **AND** diagnostics contain no input values

#### Scenario: Shared consumers perform privacy checks

- **WHEN** a dataset report, generated-data check, SQL renderer or registered transformation consumer reaches row privacy validation
- **THEN** it uses the original invocation deadline and rule-work state
- **AND** exhausted validation does not yield a successful result or publish replacement artifacts

#### Scenario: Sufficient allowance preserves privacy semantics

- **WHEN** the caller has sufficient time
- **THEN** all existing privacy decisions and early errors remain unchanged
- **AND** seeded output, caller objects and native/business-rule counters remain unchanged

#### Scenario: The internal helper receives no budget

- **WHEN** an existing internal helper call omits its budget
- **THEN** a bounded default covers the full privacy traversal
- **AND** existing positional inputs and numeric-string options remain supported
