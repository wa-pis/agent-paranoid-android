## ADDED Requirements

### Requirement: Inferred Specification Publication Shares Its Invocation Deadline

Generator MCP `infer_dataset_spec` SHALL capture its original invocation budget
before profile loading and check it before/after loading and its outer profile
safety phase. The artifact inference workflow SHALL receive the same budget,
check its existing safety, planning and optional business-rule phases, and pass
the original budget through JSON/YAML serialization and atomic publication.
An artifact-workflow call omitting a budget SHALL create one bounded invocation
budget. These checks SHALL NOT consume or reset deterministic rule-work counters.
MCP SHALL also check the original budget after constructing its metadata-only
response summary and before returning success.

#### Scenario: An existing inference phase returns after expiry

- **GIVEN** a safe inline or saved fictional profile and an admitted request
- **WHEN** loading, safety inspection, planning, business-rule validation or
  serialization completes after the captured deadline
- **THEN** the next checkpoint refuses before the next phase or publication
- **AND** no new successful inferred-spec artifact is returned
- **AND** individual phase traversal remains cooperative rather than preemptive

#### Scenario: Expiry occurs during atomic publication

- **WHEN** the original budget expires during flush/fsync or publication
- **THEN** the existing atomic publication boundary rejects the inference
- **AND** rollback restores prior output or removes newly published output only
  while the invocation-owned identity still matches
- **AND** concurrent replacements are preserved and unverifiable rollback fails

#### Scenario: Another writer creates the MCP destination after preflight

- **WHEN** a concurrent file appears before atomic inferred-spec publication
- **THEN** MCP inference refuses without replacing that file
- **AND** workspace confinement and existing sanitized transport errors apply

#### Scenario: Inference finishes with sufficient budget

- **WHEN** supported profile metadata completes all existing phases in time
- **THEN** JSON, YAML and YML retain their full existing specification bytes,
  ordering, fingerprints, source-free safety and unknown-evidence decisions
- **AND** direct writer calls retain their optional budget and default overwrite
  behavior without changing the root public Python planner signature

#### Scenario: Summary preparation expires after a timely commit

- **GIVEN** atomic specification publication completed within the budget
- **WHEN** preparing the metadata-only response summary exceeds that budget
- **THEN** MCP returns an existing sanitized deadline error
- **AND** the committed artifact remains because later response failure has no
  authority to delete it or a subsequent writer's replacement
