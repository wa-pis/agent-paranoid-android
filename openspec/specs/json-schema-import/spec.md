# JSON Schema Import Specification

## Purpose

Define the reviewed contract for bounded local JSON Schema
2020-12 metadata import into a reviewable DatasetSpec candidate. Generation
remains separate, and ordinary DatasetSpec scalar coercion applies. This
capability is included in published candidates 1.9.0rc1 and 1.9.0rc2, not published stable
1.8.2. Its exact-source package and public-artifact acceptance are recorded in
`docs/release-evidence-1.9.0rc1.md` and
`docs/release-evidence-1.9.0rc2.md`; baseline reconciliation and release
acceptance remain separate decisions.

## Requirements

### Requirement: Bounded local metadata-only subset

The importer SHALL accept only the explicitly documented flat,
single-entity 2020-12 subset and produce a typed reviewable DatasetSpec candidate.
The pure import/mapping operation SHALL require explicit entity name, row count
and seed, retain unknown semantics, and perform no generation, provider/database
access or file writes.
It SHALL translate admitted generation constraints through existing DatasetSpec
generation and scalar normalization rules, without claiming strict raw JSON
Schema instance validation or changing core models, validators or safety policy.
This baseline records the reviewed development implementation. Published
stable 1.8.2 does not include this command; package/release acceptance is separate.

#### Scenario: Explicit flat scalar schema
- **GIVEN** a bounded schema with the pinned dialect, object type, all properties
  required, additionalProperties false and supported non-nullable scalar/bound declarations
- **WHEN** a caller supplies admitted generation options
- **THEN** mapping is deterministic and uses existing typed models and rules
- **AND** synthetic assumptions are labelled separately from observed evidence.

#### Scenario: Unsupported semantics
- **GIVEN** an optional property, null/type union, unsupported keyword/type, literal enum/default,
  nested structure, annotation or local/external reference
- **WHEN** import is requested
- **THEN** the complete request is rejected without resolving references,
  copying values, dropping unsupported assertions or returning a partial candidate.

### Requirement: Translate null and bound constraints through existing policy

The importer SHALL distinguish required presence from null allowance and SHALL
enforce mapped numeric bounds through existing field rules, not distributions
alone. Mapping SHALL preserve shared safety vetoes without declassification.
It SHALL document existing DatasetSpec scalar normalization separately from
generated-row conformance and include the fixed `datasetspec_scalar_coercion`
assumption in its import result whenever the candidate contains a boolean or
integer field.

#### Scenario: Existing scalar normalization
- **GIVEN** a candidate containing a boolean or integer field
- **WHEN** later DatasetSpec validation checks supplied rows
- **THEN** its existing normalization accepts `0`/`1` and boolean text such as
  `"true"` for boolean fields, and integer text such as `"3"` for integer fields
- **AND** an integral float such as `3.0` may be refused for an integer field
- **AND** the import result reports `datasetspec_scalar_coercion` without claiming
  raw JSON Schema validation equivalence.

#### Scenario: String-only candidate
- **GIVEN** an admitted schema containing only string fields
- **WHEN** the candidate is mapped
- **THEN** the import result's assumptions omit `datasetspec_scalar_coercion`.

#### Scenario: Generated-row conformance
- **GIVEN** an admitted candidate and separate default valid generation
- **WHEN** fictional rows are generated and independently checked
- **THEN** boolean/integer values have their native types and all fields conform
  to the admitted bounds and lengths.

#### Scenario: Required non-nullable scalar
- **GIVEN** a required supported field whose scalar type excludes null
- **WHEN** the schema is mapped
- **THEN** the field stays present with nullable false and null ratio zero
- **AND** existing DatasetSpec validation rejects both null and empty-string rows
  for every admitted scalar type.

#### Scenario: Nullable declaration exceeds current mapping semantics
- **GIVEN** a scalar/null union whose empty-string semantics differ from the
  existing nullable validator
- **WHEN** import is requested
- **THEN** the declaration is refused without silently accepting that mismatch
  or changing shared validation semantics.

#### Scenario: Inclusive integer constraints
- **GIVEN** admitted integral minimum and maximum endpoints
- **WHEN** the candidate is constructed
- **THEN** it includes both the numeric generation domain and existing field rules
- **AND** a tampered out-of-range row fails business validation even when its
  integer type is valid.

#### Scenario: Safety conflict
- **GIVEN** existing name, literal or sensitivity policy rejects a mapped field
- **WHEN** final shared safety and rule checks run
- **THEN** import fails without clearing sensitivity, scaling bounds, inventing
  numeric_measure, reading source rows or authorizing preservation.

### Requirement: Bound capture and parsing with sanitized refusal

The importer SHALL enforce the smaller of its documented import ceilings and
inherited limits, retaining one original cooperative deadline. It SHALL refuse
duplicates, malformed/nonfinite input and unsupported resource expansion without
exposing input values, schema excerpts, raw keys, paths, URLs or inner exceptions.

#### Scenario: Parsing or walking exceeds admission
- **GIVEN** a schema beyond its byte/depth/node/property/name/token limits,
  duplicate keys, or an expired original deadline
- **WHEN** capture, decode, mapping or final checks reach that boundary
- **THEN** the operation returns a fixed safe reason, optionally with a bounded
  numeric location when known
- **AND** no partial candidate, generated row or published artifact is produced.

#### Scenario: Documentation does not publish a consumer
- **GIVEN** an importer proposal or capability delta
- **WHEN** their documentation checks pass
- **THEN** documentation checks alone do not authorize delivery
- **AND** local CLI registration is distinct from published packages,
  Python/MCP exports, accepted DatasetSpec baseline and release behavior.

### Requirement: Explicit review-only local CLI publication

The CLI consumer SHALL accept one admitted local schema and explicit
entity/count/seed/output options, save only a reviewable DatasetSpec JSON and
retain the original budget from capture through publication. It SHALL refuse
overwrite, source aliases, links and non-regular inputs/destinations, preserve
the captured-byte boundary and publish through the existing atomic no-overwrite
writer. The development checkout registers the reviewed command. This source
baseline does not claim inclusion in a published package or complete product-release acceptance.

#### Scenario: Explicit candidate save
- **GIVEN** an admitted schema and all required options with a fresh JSON destination
- **WHEN** the local consumer is successfully invoked
- **THEN** it saves one loadable DatasetSpec including embedded integer rules
- **AND** returns only counts, fixed assumptions, review-required status and
  the explicitly selected destination through the existing CLI envelope
- **AND** does not generate rows, contact sources/providers or issue approval.

#### Scenario: Existing or racing destination
- **GIVEN** an existing destination, input alias, symlink or another writer's
  destination appearing during serialization/installation
- **WHEN** preflight or atomic no-overwrite publication encounters it
- **THEN** the consumer fails without replacing it or modifying the input
- **AND** cleanup is limited to verified consumer-owned staging/publication.

#### Scenario: Staging setup fails before identity is available
- **GIVEN** a staged descriptor whose identity cannot be obtained during setup
- **WHEN** the writer fails before creating its buffered handle
- **THEN** the descriptor is closed
- **AND** the temporary entry is retained because safe owned-identity cleanup
  cannot distinguish it from another writer's replacement.

#### Scenario: Changed or expired capture
- **GIVEN** an oversized/non-regular input, detected descriptor/path mutation,
  or expired original budget during capture/import/serialization/publication
- **WHEN** the workflow reaches the corresponding check
- **THEN** it refuses without reopening the schema or returning a partial spec
- **AND** a catchable failure after installation uses identity-limited rollback,
  preserving another writer's replacement rather than deleting unrelated files.

#### Scenario: Sanitized CLI failures
- **GIVEN** a workflow file/import/serialization/publication failure
- **WHEN** human, JSON or debug presentation handles it after argument parsing
- **THEN** it uses the existing error envelope/exit conventions and fixed safe text
- **AND** does not disclose schema values, keys, raw input paths or inner exceptions
- **AND** unexpected workflow failures do not enter a raw debug traceback branch.
