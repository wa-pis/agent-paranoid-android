# Dataset Validation Specification

## Purpose

Validate generated datasets with deterministic code so safety and business
expectations do not depend on free-form LLM reasoning.

## Requirements

### Requirement: Row-Aware Privacy Revalidation

The enabled privacy section SHALL inspect supplied row values as well as spec
safety, using the same policy as generation and without exposing failing values.
Declared numeric CSV representations SHALL be classified as numeric values.

#### Scenario: A generated artifact has been modified

- **WHEN** a supplied string violates the synthetic sensitive-value policy
- **THEN** privacy validation fails without echoing its contents.

### Requirement: Rejected Rules And Nullable References

Rejected relationships and constraints SHALL not be validated. Null references
SHALL pass only for nullable child fields. Required identifiers SHALL reject null
or empty values even when they are not the primary key. String-pattern bounds
SHALL be checked against the complete supplied value.

#### Scenario: A rejected rule is retained for review

- **WHEN** a reviewed relationship or constraint has rejected status
- **THEN** validation skips that rule without treating it as an active invariant
- **AND** active schema and nullable-reference checks still apply

### Requirement: Schema Validation

Dataset validation SHALL check generated rows against the effective
`DatasetSpec` schema.

#### Scenario: Required fields are missing

- **GIVEN** generated rows for an entity
- **WHEN** a required field from the spec is absent
- **THEN** validation reports the entity, field, and failing condition
- **AND** the validation result is not valid

#### Scenario: Field type does not match

- **GIVEN** generated rows with field values
- **WHEN** a value violates the field data type or declared nullability
- **THEN** validation reports a deterministic failure

### Requirement: Relationship Validation

Dataset validation SHALL verify declared relationships between generated
entities.

#### Scenario: Child rows reference parent rows

- **GIVEN** a child entity has a foreign-key relationship to a parent entity
- **WHEN** validation runs
- **THEN** child references point to generated parent identifiers
- **AND** source identifiers are not required or reused

### Requirement: Constraint Validation

Dataset validation SHALL evaluate executable constraints and rule outcomes.

#### Scenario: Temporal or formula rule is declared

- **GIVEN** a `DatasetSpec` contains temporal, conditional, formula, or
  aggregate constraints
- **WHEN** validation runs
- **THEN** each supported constraint is evaluated by deterministic code
- **AND** failures appear in the validation report

### Requirement: Privacy Validation

Dataset validation SHALL check generated outputs for privacy violations where
the workflow has enough context.

#### Scenario: Sensitive source values are available for comparison

- **GIVEN** source CSV data is available to the local workflow
- **WHEN** generated data is validated
- **THEN** generated rows are checked for copied source rows
- **AND** sensitive raw source values are not accepted in generated output

### Requirement: Reviewable Reports

Validation SHALL produce reviewable artifacts.

#### Scenario: Validation completes

- **GIVEN** generated data and an effective spec
- **WHEN** validation runs
- **THEN** the workflow writes or returns a report with validity, checked
  sections, failures, and relevant row-count context

### Requirement: Validation Settings Have Executable Semantics

Every supported validation setting SHALL affect deterministic validation
behavior and SHALL be recorded in the resulting report or manifest.

#### Scenario: A validation section is disabled

- **GIVEN** a valid `DatasetSpec` disables a supported validation section
- **WHEN** validation runs
- **THEN** that section is omitted according to the documented behavior
- **AND** the report identifies the effective validation settings

#### Scenario: Fail-fast validation finds a failure

- **GIVEN** `fail_fast` is enabled
- **WHEN** an enabled validation section fails
- **THEN** later sections do not run or appear in the report
- **AND** the completed report retains the effective settings

### Requirement: Privacy Assurance Claims Are Bounded

Privacy validation SHALL distinguish deterministic safety checks from
statistical privacy guarantees that the project does not provide.

#### Scenario: Source-row comparison passes

- **GIVEN** source data is available and no complete generated row exactly
  matches a source row
- **WHEN** an operator reviews the result
- **THEN** documentation explains that only exact complete-row reuse was
  checked
- **AND** the result is not presented as differential privacy, anonymity, or
  protection against re-identification

### Requirement: Business-Rule Format Is Reviewable And Executable

The standalone BusinessRules format SHALL have a JSON Schema generated from
its runtime model and an annotated, source-free example covering every current
rule family, condition predicate and optional model field. The example SHALL
include a compatible DatasetSpec and executable generation/validation evidence.
Documentation SHALL distinguish assignment from checks, structural schema
validation from runtime privacy/reference validation, and approximate scenario
weights from exact quotas. This does not change runtime rule semantics.

#### Scenario: Reader explores the complete business-rule format

- **GIVEN** the complete checked-in example and its companion specification
- **WHEN** generation runs in valid mode with the documented seed
- **THEN** native and business-rule validation succeed without source data
- **AND** rules can be supplied separately or embedded in the reviewed spec

#### Scenario: Models change without updating the reference

- **GIVEN** a new rule family, model field or changed structural contract
- **WHEN** schema freshness and example contract tests run
- **THEN** missing schema/example coverage fails the checks
- **AND** unsupported formula or condition capabilities are not inferred
  from JSON Schema alone

### Requirement: Generated Utility Evidence Is Bounded and Hash-Bound

Validation SHALL bind additive utility evidence to the canonical effective spec
fingerprint and SHALL distinguish measured generated checks from unknown source
fidelity without changing generation or legacy report readability.

#### Scenario: A declared section is disabled or skipped
- **WHEN** disabled settings or fail-fast prevent relational or temporal validation
- **THEN** active declarations remain counted but their checks are marked not run
- **AND** rejected declarations are excluded from the active count

#### Scenario: Measured zero and no observations differ
- **WHEN** declared relationships have zero resolved references or no checked references
- **THEN** resolution ratios are respectively zero or null
- **AND** generated parent key-domain counts remain distinct from source cardinality
- **AND** source orphan/fan-out rates and unmodeled relationship counts stay unknown

#### Scenario: Native temporal constraints are validated
- **WHEN** an active temporal constraint runs
- **THEN** its report records checked and failed row counts without endpoint values
- **AND** empty data records zero observations without claiming source temporal fidelity
- **AND** collection shares existing work and deadline budgets without rescanning rows

#### Scenario: Evidence is compared with a changed specification
- **WHEN** an operator compares a utility spec hash to the generation manifest or a changed spec
- **THEN** the same effective spec has the same canonical hash and a changed spec differs
- **AND** old reports lacking utility evidence remain readable

### Requirement: Explicit Relational Scenario Reconciliation

A spec containing relational_scenarios SHALL receive mandatory final schema,
privacy, native/business constraint and exact requested/observed relationship
reconciliation even when optional validation settings are disabled. Evidence
SHALL bind the effective spec and resolved sizes, return counts without keys,
and distinguish matching controlled-invalid expectations from dataset validity.

#### Scenario: Controlled invalid counts match the declaration
- **WHEN** generated missing-parent references and fan-out match every declared quota
- **THEN** expectations_met may be true while ordinary validity and validation_valid remain false
- **AND** SQL export requiring valid foreign keys rejects before publication

#### Scenario: A writer receives changed rows
- **WHEN** final rows violate a quota, an unscoped relationship or a mandatory invariant
- **THEN** the writer rejects before publishing replacement artifacts

### Requirement: RC3 feedback contract
Relationship validation SHALL report zero checked and passed links when none are declared. It SHALL report per-link resolution and cardinality without key values. Active links SHALL have matching field types and a unique binding per child field.

#### Scenario: Deterministic enforcement
- **WHEN** the corresponding CLI or direct service is invoked
- **THEN** the contract is enforced before publication and tested with fictional inputs

### Requirement: Conservative inferred field bindings
CSV inference SHALL require matching descriptive identifier names and field
types. Generic keys and multiple candidate parent domains SHALL require explicit
reviewed declarations. Old cached inferences SHALL be invalidated.

#### Scenario: Unrelated numeric domains overlap
- **GIVEN** customer_id and product_id contain the same fictional integers
- **WHEN** folder profiling runs
- **THEN** no relationship is inferred between those fields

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

### Requirement: Dataset normalization shares the invocation deadline

Dataset scalar normalization SHALL reuse the invocation budget from dataset
reports and combined generated-dataset validation. It SHALL check the
cooperative deadline at entry/completion, schema entity/field preparation and
supplied entity/row/cell traversal, including malformed, empty, nullable,
unknown-field and no-conversion paths. It SHALL check after parser/nullable
processing before copying or assigning a converted row. Omitted internal
budgets SHALL receive one bounded default. Normalization SHALL NOT charge or
reset native/business-rule work. Sufficient-budget parsing, ordered errors,
copy-on-write identity, caller objects, exact text/DECIMAL and seeded outputs
SHALL remain unchanged. This does not promise hard CPU/RSS preemption or cover
spec/profile safety scans.

#### Scenario: The caller deadline expires in scalar parsing

- **WHEN** a parser expires the caller budget during normalization
- **THEN** the helper raises the existing generation-limit error before the next row copy, assignment or parse
- **AND** the caller does not receive a partially normalized result

#### Scenario: Time expires at a preparation or continuation boundary

- **WHEN** field preparation or an empty, native, nullable, unknown-field or malformed-input path reaches expiry
- **THEN** the next cooperative checkpoint rejects before returning a normalization result
- **AND** new timeout diagnostics contain no input values

#### Scenario: Report and combined consumers normalize data

- **WHEN** report construction, combined writer validation or PostgreSQL SQL rendering reaches the normalizer
- **THEN** both reconciliation call sites forward the original invocation budget
- **AND** expiry publishes no successful replacement artifact and preserves caller rows

#### Scenario: Sufficient allowance preserves normalization semantics

- **WHEN** the invocation has sufficient time
- **THEN** parsing, error order, identity and copy-on-write results match the prior behavior
- **AND** text, DECIMAL, seeded results, caller objects and native/business-rule counters remain unchanged

#### Scenario: An internal call omits its budget

- **WHEN** a compatible two-argument internal normalizer call supplies no budget
- **THEN** one bounded default covers preparation and the complete traversal
- **AND** no other consumer's invocation budget is restarted

### Requirement: Dataset Specification Safety Shares Its Invocation Deadline

When generation preflight, mandatory generated-data checks, dataset validation,
PostgreSQL SQL rendering, scalable admission, tiled generation or streaming CSV
runs a dataset specification safety scan, the system SHALL use the already
active invocation budget. The scan SHALL cooperatively check entry, completion,
entity and field traversal and each nested privacy rule, category, masked
pattern and exact DECIMAL candidate. It SHALL refuse an expired result before
continuing safety traversal or downstream work. Safety scans SHALL NOT consume
deterministic rule-work units or reset either allowance. A local scalable bundle
workflow SHALL use the same policy budget for early specification admission
and writer admission.

#### Scenario: An expired budget cannot admit a scan
- **GIVEN** a covered caller's invocation budget has already expired
- **WHEN** specification safety validation starts
- **THEN** it rejects even an empty traversal without reaching downstream work.

#### Scenario: Expiry prevents the next classification
- **GIVEN** a fictional spec has several fields or metadata candidates
- **WHEN** the original deadline expires during classification
- **THEN** the scan refuses at the next checkpoint before inspecting another candidate
- **AND** the error contains no candidate value.

#### Scenario: The final detector cannot return after expiry
- **GIVEN** only the last candidate remains
- **WHEN** the deadline expires in its classifier
- **THEN** the scan rejects even if that candidate would otherwise pass or fail privacy validation.

#### Scenario: Spec safety remains mandatory where it was mandatory
- **GIVEN** optional privacy reporting is disabled during generation
- **WHEN** the deadline expires in the mandatory post-solve specification scan
- **THEN** the original deadline still blocks the generated result.

#### Scenario: Sufficient time preserves existing decisions
- **GIVEN** the same specification and enough time for its scan
- **WHEN** a caller supplies its invocation budget
- **THEN** accepted specifications and sanitized privacy diagnostics stay unchanged
- **AND** the scan spends no rule-work units.

#### Scenario: Early scalable admission respects the MCP request
- **GIVEN** a scalable generation request has an active MCP deadline
- **WHEN** the deadline expires in the early admission scan before writer setup
- **THEN** the request fails at that scan without inspecting another candidate or creating an output.

#### Scenario: Local scalable admission reuses the original deadline
- **GIVEN** local scalable generation has a one-second policy budget and early admission uses 0.6 seconds
- **WHEN** classification of the writer admission scan's last candidate uses another 0.6 seconds
- **THEN** the writer rejects the expired result before checking output capacity or creating a staging directory
- **AND** the writer does not start a new allowance.
