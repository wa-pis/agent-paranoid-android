## ADDED Requirements

### Requirement: Comparable Production Refactoring Evidence

The refactoring program SHALL retain its original baseline and measurement
methods and SHALL distinguish a passing increment from program completion.

#### Scenario: A partial extraction passes its tests

- **GIVEN** an internal extraction passes focused tests and independent review
- **WHEN** whole-package production metrics still exceed the original thresholds
- **THEN** the program remains in progress
- **AND** a smaller old function is not reported as lower total complexity
- **AND** historical technical GO does not stop the remaining authorized work

#### Scenario: Similar configuration policies are consolidated

- **GIVEN** PostgreSQL and Trino have repeated environment parsing policy
- **WHEN** a shared implementation replaces those repeated decisions
- **THEN** both adapters retain their error types, messages and precedence
- **AND** allowlists, limits, explicit opt-ins and credential-resolution order remain enforced
- **AND** regression evidence exercises each source adapter without a live database

#### Scenario: The original program completes

- **GIVEN** comparable whole-package measurements meet the original reduction,
  complexity, duplication and cycle criteria
- **WHEN** the exact complete source passes applicable compatibility, safety,
  coverage, performance, artifact, independent-review and CI gates
- **THEN** a new GO/NO-GO identifies that exact source and evidence limitations
- **AND** publication remains prohibited until a separate owner decision
