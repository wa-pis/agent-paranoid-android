## MODIFIED Requirements

### Requirement: Stable Documentation Is Task Oriented

Public documentation SHALL default to concise guidance for the latest publicly
verified stable release. Primary navigation SHALL prioritize user tasks and
canonical reference over release history, RC progress and acceptance evidence.
Consolidation SHALL retain operation-specific safety preconditions and preserve
historical evidence and accepted architectural decisions.

#### Scenario: Reader completes a current task

- **GIVEN** the stable documentation entry point
- **WHEN** a reader follows demo, generation, rules or transformation guidance
- **THEN** the route explains purpose, prerequisites, executable steps and result
- **AND** it does not require reading historical RC or acceptance narratives
- **AND** source-free generation and mixed-origin transformation stay distinct,
  including local approval conditions when preserving source values

#### Scenario: Historical material remains available

- **GIVEN** an old release or RC page removed from primary navigation
- **WHEN** a reader opens its previous link or uses the explicit archive
- **THEN** the evidence remains accessible with its original version/source identity
- **AND** its status is distinguishable from current stable guidance

#### Scenario: An unpublished stable preparation retains verified guidance

- **GIVEN** a valid numeric stable project version is newer than the verified stable recommendation
- **AND** README identifies ``Stable `{version}` is being prepared locally``
- **AND** matching status contains `**Unpublished stable promotion preparation.**`
- **AND** matching evidence contains both `**Unpublished acceptance checklist.**` and `**Release scope: stable promotion preparation.**`
- **WHEN** release-documentation preparation checks run
- **THEN** the explicitly unpublished preparation passes without requiring an RC suffix or claiming that the stable project version is published
- **AND** contradictory or mismatched preparation/publication markers are rejected
- **AND** verified stable installation pins, default guidance and catalog remain on the existing publicly verified release
- **AND** no source, dataset, preservation or transformation activation authority is inferred
