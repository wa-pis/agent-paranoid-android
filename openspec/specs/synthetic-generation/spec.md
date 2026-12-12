# Synthetic Generation Specification

## Purpose

Generate deterministic synthetic datasets from explicit specs or safe profile
metadata while preserving schema intent, relationships, and safety guarantees.

## Requirements

### Requirement: Deterministic Seeded Output

Synthetic generation SHALL be reproducible from the same effective spec, seed,
row count, mode, and output format.

#### Scenario: Same seed is reused

- **GIVEN** a reviewed `DatasetSpec` and seed
- **WHEN** generation is run twice with the same options
- **THEN** generated values and relationship wiring are deterministic
- **AND** generation artifacts record the seed used

#### Scenario: Seed is changed

- **GIVEN** a reviewed `DatasetSpec`
- **WHEN** generation is run with a different seed
- **THEN** generated rows may differ
- **AND** the output still satisfies the same validation expectations

### Requirement: No Source Row Copying

Synthetic generation SHALL NOT copy, shuffle, duplicate, or export source rows.
The presence of a separate selective-transformation policy or local approval
receipt SHALL NOT change this rule for existing generation entrances.
Private selective-transformation development and isolated fictional-input tests
SHALL NOT enable source reuse in these entrances. Such development may precede
final implementation review; public transformation activation SHALL remain
gated by matching amendments, passing end-to-end safety tests and independent
review. No user-data approval is implied by permission to develop or test.

Any activation amendment SHALL name a separate mixed-origin entrance rather
than modifying synthetic generation. Local controlling-terminal approval SHALL
bind exact policy, source, classification, displayed review and referenced
mapping/generation-policy bytes. Agents SHALL only consume matching receipts,
never issue or broaden them. Unknown, sensitive or conflicting preservation
and default DECIMAL preservation SHALL remain blocked. Private `derive` SHALL
NOT become public through this amendment. Registration SHALL remain unavailable
until matching policy amendments, executable interface evidence and independent
safety review of the exact activation SHA are complete.

#### Scenario: Private transformation review has completed

- **GIVEN** a private implementation has passing fictional-input tests and
  independent AI safety review
- **WHEN** public activation amendments or registration have not completed
  their required gates
- **THEN** public transformation execution remains unavailable
- **AND** generation cannot consume transformation preservation authority

#### Scenario: CSV-derived profile drives generation

- **GIVEN** a profile inferred from source CSV files
- **WHEN** synthetic data is generated
- **THEN** source identifiers are regenerated synthetically
- **AND** generated rows are checked against source rows where source data is
  available to the workflow

#### Scenario: Transformation material cannot enable generation reuse

- **GIVEN** a transformation policy or receipt referring to local source data
- **WHEN** a normal generation entrance is called
- **THEN** that entrance remains source-free and does not consume the policy
  or receipt as permission to copy original values.

### Requirement: Reviewable DatasetSpec Contract

Generation and validation SHALL run from a reviewable `DatasetSpec` contract.
No parallel public generation specification is supported.

#### Scenario: Spec is inferred from a profile

- **GIVEN** a safe dataset profile
- **WHEN** a `DatasetSpec` is inferred
- **THEN** it declares entities, fields, row counts, relationships,
  constraints, privacy rules, generation settings, and validation settings
- **AND** users can inspect or edit it before generation

#### Scenario: Removed specification shape is supplied

- **GIVEN** a file with the removed top-level `table` or `tables` shape
- **WHEN** generation or validation is requested
- **THEN** the command fails before rows are processed
- **AND** the error points to the version `0.6.0` migration guide

#### Scenario: Single-CSV workflow writes its effective spec

- **GIVEN** a CSV file is processed by the complete generation workflow
- **WHEN** review artifacts are published
- **THEN** the effective `DatasetSpec` is written as `dataset_spec.json`

### Requirement: DatasetSpec Version Compatibility

DatasetSpec readers SHALL accept only explicitly supported schema versions and
SHALL fail closed on unknown versions.

#### Scenario: Unknown schema version is supplied

- **GIVEN** a DatasetSpec with a `schema_version` not listed as supported
- **WHEN** a file or profile adapter attempts to load it
- **THEN** loading fails before generation or validation
- **AND** the error lists the schema versions supported by the package

#### Scenario: Schema version is deprecated

- **GIVEN** a supported DatasetSpec version is scheduled for removal
- **WHEN** the deprecation is released
- **THEN** the changelog and migration documentation identify the replacement
- **AND** the old version remains readable for at least one feature release and
  90 days unless an urgent security issue requires earlier removal

### Requirement: Bounded Generation

Generation SHALL enforce configured row-count limits before writing output.

#### Scenario: Requested row count is above the limit

- **GIVEN** a configured maximum generation count
- **WHEN** a command or spec requests more rows than allowed for an entity
- **THEN** generation is rejected before partial output is committed

### Requirement: Atomic Output Bundles

Dataset generation SHALL avoid leaving partially assembled output bundles as
successful results.

#### Scenario: Generation bundle is written

- **GIVEN** an output folder is requested
- **WHEN** generation, validation, and manifest creation complete
- **THEN** the folder contains generated data, effective spec, validation
  report, and generation manifest
- **AND** input and output paths are distinct

### Requirement: Cross-Table Average Reconciliation

Aggregate mappings SHALL support deterministic average reconciliation across
a declared parent-child relationship.

#### Scenario: Child values include nulls

- **GIVEN** an average mapping from a parent field to a numeric child field
- **WHEN** generated child rows contain numeric and null values
- **THEN** the parent field equals the average of non-null numeric values
- **AND** validation applies the same rule

#### Scenario: Trino average consistency is profiled

- **GIVEN** allowlisted parent and child tables
- **WHEN** average mapping profiling is requested
- **THEN** the server executes a fixed grouped `avg` query
- **AND** returns only aggregate consistency metadata

### Requirement: Controlled Negative Rule Coverage

Negative and mixed generation SHALL create deterministic, validator-observable
violations across supported field and row business rules.

#### Scenario: Several rules apply to one table

- **GIVEN** a table with multiple supported field and row rules
- **WHEN** enough rows are selected for invalid generation
- **THEN** invalid cases are distributed across the applicable rules
- **AND** repeated generation with the same seed produces identical rows
- **AND** business validation reports the intentional failures

#### Scenario: A numeric bound receives a non-numeric value

- **GIVEN** a field rule with a numeric minimum or maximum
- **WHEN** validation receives a non-null, non-empty, non-numeric value
- **THEN** the bound validation fails closed

### Requirement: Controlled Cross-Table Negative Cases

Negative and mixed generation SHALL create deterministic, validator-observable
violations for supported cross-table business rules without modifying
unrelated parent or row values.

#### Scenario: Foreign key is selected

- **GIVEN** generated child rows satisfy a foreign-key rule
- **WHEN** a child row is selected for that negative case
- **THEN** its child key is replaced with a synthetic key absent from the
  generated parent keys
- **AND** parent rows remain unchanged
- **AND** foreign-key validation reports the violation

#### Scenario: Concrete aggregate field is selected

- **GIVEN** generated rows satisfy an aggregate-formula rule over a concrete
  numeric field
- **WHEN** a row is selected for that negative case
- **THEN** only that configured field is perturbed outside the rule tolerance
- **AND** aggregate validation reports the violation

#### Scenario: Count aggregate is configured

- **GIVEN** an aggregate-formula rule uses `field: "*"`
- **WHEN** controlled invalid cases are compiled
- **THEN** no automatic row-count mutation is created
- **AND** the rule remains available for validation

### Requirement: Reviewable Negative Validation Artifacts

Controlled invalid generation SHALL record bounded expected and observed
business-rule violation counts without including generated row values. Expected
counts SHALL include collateral rule failures caused by selected mutations.
Injection SHALL refuse an invalid business-rule baseline before mutation,
without treating pre-existing failures as authorized invalid cases.
Accounting SHALL retain shared operation and deadline budgets.

#### Scenario: Selected violations are observed

- **GIVEN** controlled invalid generation selects one or more rule violations
- **WHEN** business validation runs
- **THEN** the report records expected and observed counts per rule
- **AND** `expectations_met` is true when no expected violation is missing and
  no unexpected violation is observed

#### Scenario: Selected mutation breaks overlapping rules

- **GIVEN** a selected mutation breaks a required rule and a conditional-required
  rule, or a row formula and an aggregate formula
- **WHEN** before/after audits establish newly caused failures
- **THEN** every caused failure is included in the expected counts
- **AND** the selected rule is not counted twice for the same mutation

#### Scenario: An unplanned failure is observed

- **GIVEN** validation observes more failures than generation selected or caused
- **WHEN** the business-validation report is produced
- **THEN** the excess is counted as unexpected
- **AND** no generated row values are added to the manifest summary

#### Scenario: A baseline is already invalid

- **GIVEN** one or more business rules fail before controlled invalid injection
- **WHEN** negative or mixed injection starts
- **THEN** it refuses the invalid baseline before mutation with a value-free error
- **AND** a selected mutation cannot authorize or silently repair that failure

#### Scenario: A selected mutation does not produce its violation

- **GIVEN** a selected invalid mutation leaves its selected rule satisfied
- **WHEN** final validation compares planned and observed counts
- **THEN** the missing expected violation remains visible
- **AND** collateral accounting cannot silently mark the run accepted

### Requirement: CLI And MCP Negative Reproducibility

The project SHALL provide a checked-in synthetic example that produces the
same controlled invalid cases through CLI and generator MCP interfaces.

#### Scenario: Equivalent inputs are used

- **GIVEN** the same reviewed spec, business rules, seed, mode, and invalid
  ratio
- **WHEN** generation runs once through CLI and once through generator MCP
- **THEN** both interfaces write identical synthetic row files
- **AND** their business-validation reports contain matching expected and
  observed violation counts

### Requirement: Optional Integration Packaging

The base package SHALL support CSV and JSON generation without installing
Parquet, MCP, SQL parser, or Trino dependencies.

#### Scenario: Minimal package is installed

- **GIVEN** only base dependencies are installed
- **WHEN** `test-data-agent doctor` runs
- **THEN** core checks and CSV smoke generation pass
- **AND** unavailable integrations are reported as optional

### Requirement: Semantic Providers Cannot Bypass Privacy Validation

The Python generation API SHALL accept optional semantic value providers only
through a row-free, deterministic contract.

#### Scenario: A provider supplies an organization-specific value

- **GIVEN** a non-sensitive semantic field and a configured provider
- **WHEN** the provider returns a candidate with the declared field type
- **THEN** the candidate is used only after core privacy validation succeeds
- **AND** the provider receives no source rows, samples, or credentials

#### Scenario: A provider targets sensitive data

- **GIVEN** an identifier or conservatively sensitive field
- **WHEN** generation runs with a semantic provider
- **THEN** the provider is not called for that field
- **AND** core synthetic generation remains authoritative

#### Scenario: A provider returns unsafe output

- **GIVEN** a semantic provider returns recognizable PII, a secret, an invalid
  type, or an oversized value
- **WHEN** core generation validates the candidate
- **THEN** generation fails before the value is returned

### Requirement: Generation Entry Points Enforce Spec Safety

Every supported Python, CLI, agent, and generator MCP entry point SHALL
validate the complete `DatasetSpec` before generating rows or publishing
artifacts.

#### Scenario: A manually constructed spec contains unsafe sensitive values

- **GIVEN** a `DatasetSpec` contains a categorical value or distribution that
  violates the effective privacy policy
- **WHEN** any supported generation entry point receives the spec
- **THEN** generation fails before rows or artifacts are written
- **AND** the error identifies the entity and field without exposing the value

#### Scenario: Equivalent adapters receive a safe reviewed spec

- **GIVEN** the same reviewed spec, seed, and supported runtime
- **WHEN** generation runs through Python, CLI, agent, or MCP
- **THEN** every adapter applies the same core safety policy
- **AND** valid output retains the public artifact contract

### Requirement: Reproducibility Claims Are Bounded And Evidenced

Generation SHALL distinguish logical reproducibility from byte-for-byte
identity and SHALL record the effective components that can affect output.

#### Scenario: A bundle records reproducibility inputs

- **GIVEN** a fixed spec, seed, locale, runtime, dependency set, serializer,
  and generator algorithm version
- **WHEN** generation completes
- **THEN** the manifest records those effective identities and fingerprints
- **AND** documentation states the reproducibility level they support

#### Scenario: A supported Faker locale is requested

- **GIVEN** a supported locale and fixed seed
- **WHEN** locale-backed values are generated
- **THEN** Faker uses that locale deterministically
- **AND** an unsupported locale fails with a generation error

### Requirement: Approved Relational Semantics Are Preserved

Generation SHALL preserve approved foreign-key, distribution-shape, temporal,
formula, and aggregate business semantics without copying source rows or raw
sensitive values.

#### Scenario: Related entities are generated from approved metadata

- **GIVEN** reviewed relationship and rule metadata for multiple entities
- **WHEN** a dataset is generated with a fixed seed
- **THEN** requested foreign keys, temporal rules, and business invariants
  validate
- **AND** values remain synthetic while retaining configured ranges, ratios,
  distributions, and order-of-magnitude characteristics

#### Scenario: A summary requires reconciliation

- **GIVEN** reviewed grouped-total, component, partition, coverage, balancing,
  or cross-table aggregate formulas
- **WHEN** generation completes
- **THEN** deterministic validation verifies every requested formula
- **AND** a violation prevents the dataset from being reported as valid

### Requirement: SQL Export Contains Synthetic Inserts Only

SQL export SHALL serialize freshly generated synthetic rows as deterministic
`INSERT` statements with quoted identifiers and escaped literals.

#### Scenario: A reviewed spec is exported as SQL

- **GIVEN** a safe reviewed `DatasetSpec`, explicit seed, and SQL output format
- **WHEN** generation succeeds
- **THEN** each entity is written to a bounded `.sql` artifact
- **AND** the artifact contains generated rows only, never source rows
- **AND** caller-provided SQL expressions are not accepted as values

### Requirement: Executable Rule Selection And Ordering
Rejected constraints and relationships SHALL neither mutate nor validate rows.
Formula assignments SHALL execute in dependency order; cycles and duplicate
targets SHALL fail with a value-free error.

#### Scenario: Dependent formulas are reversed
- **WHEN** c = b * 2 precedes b = a * 2 in the spec
- **THEN** b is computed before c and both validate.

### Requirement: Nullable Relationships And Complete Field Bounds
Nullable non-primary-key foreign keys SHALL preserve generated nulls and accept
them during validation. Required identifiers SHALL reject missing values.
String-pattern bounds SHALL include the complete generated string.

#### Scenario: Nullable foreign key is generated

- **GIVEN** a nullable non-primary-key foreign key
- **WHEN** generation selects a null value
- **THEN** validation accepts that null without rewriting it to an identifier
- **AND** missing required identifiers remain invalid

### Requirement: Valid Publication And Row Privacy
Non-negative generation SHALL validate all schema, relationship, and constraint
invariants regardless of report toggles, before returning or publishing rows.
Row privacy SHALL be checked in every mode and after business-rule mutation.
Standalone validation with privacy enabled SHALL inspect the supplied rows.
Numeric CSV decoding SHALL NOT weaken the strict classification of strings
returned by generation formulas or business-rule callbacks. An active aggregate
mapping without an active relationship SHALL fail validation.

#### Scenario: A rule mutation invalidates an earlier invariant
- **WHEN** final rows fail a required invariant in valid mode
- **THEN** generation fails without publishing or replacing an output bundle.

#### Scenario: Controlled negative generation
- **WHEN** an explicit negative or mixed mode is requested
- **THEN** invalid rows remain available with their validation evidence
- **AND** unsafe row values still prevent publication.

### Requirement: Unequal Relational Sizes Have Executable Acceptance

Seeded generation SHALL preserve declared unequal entity counts and nullable
foreign-key behavior consistently through direct and CLI entry points.

#### Scenario: Parent and child counts differ with nullable keys
- **WHEN** reviewed parent and child sizes differ and child keys are all null or all non-null
- **THEN** direct and CLI seeded runs have identical rows and exact declared counts
- **AND** non-null child references resolve to generated parent keys
- **AND** independent identifier domains remain disjoint and input specs remain unchanged

#### Scenario: Supplied relations are empty
- **WHEN** direct or CLI validation receives empty parent or child relations
- **THEN** relationship metrics distinguish no references from a real orphan
- **AND** schema validation still rejects mismatch with positive declared row counts
- **AND** validation does not mutate supplied files

### Requirement: Exact Whole-Second Temporal Sampling Bounds

Date and datetime range sampling SHALL compute the admissible whole-second
span without floating-point duration rounding. Generated samples SHALL remain
within the supplied temporal endpoints, including long fractional intervals
and compatible timezone offsets. Existing whole-second sampling and fallback
endpoint values SHALL remain unchanged. An effective interval whose fallback
endpoint conflicts with a supplied bound SHALL reject before publication.

#### Scenario: A long interval has a fractional upper endpoint
- **GIVEN** valid reviewed datetime endpoints separated by many centuries
- **WHEN** sampling selects the largest admissible whole-second offset
- **THEN** the result does not exceed the supplied upper endpoint
- **AND** the result retains the lower endpoint's microsecond and timezone basis

#### Scenario: A subsecond interval contains no further whole-second offset
- **WHEN** the positive interval is shorter than one second
- **THEN** sampling returns the lower endpoint without inventing finer precision

#### Scenario: A supplied partial bound conflicts with the default endpoint
- **WHEN** applying the existing missing-bound defaults yields minimum greater than maximum
- **THEN** generation rejects with a value-free recovery hint to supply ordered explicit bounds
- **AND** no previous dataset or manifest is replaced

### Requirement: Reviewed Controlled Relational Scenarios

Optional relational scenarios SHALL be explicit synthetic declarations bound to
the effective specification and resolved entity sizes, separate from ordinary
valid foreign-key generation.

#### Scenario: An explicit scenario requests controlled orphans
- **WHEN** a reviewed scenario selects an active edge and an eligible exact orphan count
- **THEN** only controlled-invalid mode may generate those synthetic missing keys
- **AND** validation records expected and observed invalid references without claiming validity
- **AND** valid mode rejects the request before publication

#### Scenario: A generated fan-out allocation is requested
- **WHEN** a reviewed allocation names generated parent ordinals and child counts
- **THEN** its totals must match eligible generated children within existing budgets
- **AND** impossible, ambiguous or conflicting allocations reject before publication
- **AND** no source values, row mappings or inferred source histogram are consumed

#### Scenario: No relational scenario is supplied
- **WHEN** callers omit the new declaration
- **THEN** existing seeded assignment, count and mode contracts remain unchanged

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

### Requirement: Rejected relationship isolation in scenarios

Relational scenario allocation SHALL use the reviewed active relationship and
SHALL ignore rejected relationships with the same endpoints.

#### Scenario: Rejected cardinality precedes active relationship
- **GIVEN** a rejected one-to-one relationship and an active many-to-one relationship with identical endpoints
- **WHEN** a valid declared fan-out assigns multiple children to one parent
- **THEN** generation uses the active cardinality and reconciles the declared counts

### Requirement: Supported Modes And Folder Publication
Dataset generation SHALL execute the reviewed edge and load_test modes with
shared relationship, business-rule, privacy and resource enforcement. Unknown
modes SHALL reject before publication. Explicit folder overwrite SHALL stage
and reconcile a complete replacement and restore prior output on failure;
without overwrite existing nonempty output SHALL remain unchanged.
Negative/mixed publication SHALL remain labelled by validation status.

The archived RC3 refusal requirement was superseded by the accepted
`generation-modes-and-folder-overwrite` change; its historical delta remains in
the archive. The `generation` capability records the replacement scenarios.

#### Scenario: Deterministic enforcement
- **WHEN** the corresponding CLI or direct service is invoked
- **THEN** the contract is enforced before publication and tested with fictional inputs
