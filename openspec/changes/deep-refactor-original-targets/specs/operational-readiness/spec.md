## ADDED Requirements

### Requirement: Comparable Production Refactoring Evidence

The refactoring program SHALL retain its original baseline and measurement
methods and SHALL distinguish a passing increment from program completion.
Under the owner direction dated 2027-01-02, numerical LOC, Radon CC and F/E
targets SHALL be advisory and SHALL NOT be release or program-completion gates.
Metric-only automatic work SHALL remain paused; targeted work SHALL require a
confirmed defect, security risk, measured bottleneck, substantial maintenance
cost, agreed feature or demonstrated architectural obstacle.

#### Scenario: A partial extraction passes its tests

- **GIVEN** an internal extraction passes focused tests and independent review
- **WHEN** whole-package production metrics still exceed the original thresholds
- **THEN** unmet original targets remain reported as unmet advisory objectives
- **AND** a smaller old function is not reported as lower total complexity
- **AND** historical technical GO does not authorize new metric-only work

#### Scenario: Similar configuration policies are consolidated

- **GIVEN** PostgreSQL and Trino have repeated environment parsing policy
- **WHEN** a shared implementation replaces those repeated decisions
- **THEN** both adapters retain their error types, messages and precedence
- **AND** allowlists, limits, explicit opt-ins and credential-resolution order remain enforced
- **AND** regression evidence exercises each source adapter without a live database

#### Scenario: The owner changes priorities before numerical targets are met

- **GIVEN** original reduction and complexity targets remain unmet
- **WHEN** the owner prioritizes accepted-RC stable preparation and usefulness
- **THEN** the metric-driven program is paused without declaring targets achieved
- **AND** confirmed useful changes retain applicable compatibility, safety,
  coverage, performance, artifact, independent-review and CI gates
- **AND** a release GO/NO-GO identifies exact source and evidence limitations
- **AND** publication remains prohibited until a separate owner decision
