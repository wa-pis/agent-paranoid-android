## ADDED Requirements

### Requirement: Schema traversal shares the invocation deadline

Deterministic schema validation SHALL use the existing invocation budget when
called from dataset reports, mandatory generated-data checks and transformation
batch final validation. It SHALL check the cooperative deadline at entry,
completion and within entity, field preparation, row, primary-key and cell
traversal, including malformed, absent and nullable-input paths. An omitted
internal helper budget SHALL receive a bounded default. Schema checks SHALL
NOT consume the existing native/business-rule evaluation allowance. This is
cooperative deadline enforcement, not a hard CPU or memory limit.

#### Scenario: A caller budget is already expired

- **WHEN** schema validation starts with an expired invocation budget
- **THEN** it raises the existing generation-limit error before schema work
- **AND** does not create a replacement clock or allowance

#### Scenario: Time expires during traversal

- **WHEN** a controlled deadline expires inside schema traversal, including a wide row or primary-key check
- **THEN** validation stops at the next schema checkpoint before further type checks or a returned result
- **AND** malformed rows, absent entities and nullable cells cannot bypass that deadline

#### Scenario: Shared consumers perform final schema checks

- **WHEN** public validation, generation or a registered transformation consumer reaches its schema stage
- **THEN** that stage uses the same invocation budget, including batch final schema validation
- **AND** exhausted validation does not yield a trusted result or publish replacement artifacts

#### Scenario: Sufficient allowance preserves established behavior

- **WHEN** an invocation has sufficient time
- **THEN** schema reports, error order, seeded generated results and caller data are unchanged
- **AND** the existing native/business-rule evaluation counter is unchanged by schema work

#### Scenario: No invocation budget is supplied to the internal helper

- **WHEN** the internal schema helper is called without a budget
- **THEN** its traversal is subject to a bounded default cooperative deadline
- **AND** existing two-argument calls remain supported
