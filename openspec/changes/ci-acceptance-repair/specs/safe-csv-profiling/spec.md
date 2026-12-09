## ADDED Requirements

### Requirement: Portable isolated distinct backend initialization

The distinct backend SHALL configure private scratch storage before disabling
external access and SHALL disable external access before registering or
consuming the digest stream on every supported platform.

#### Scenario: Native constructor option order differs by platform

- **GIVEN** a private empty scratch directory and an unopened digest stream
- **WHEN** the backend initializes its empty connection
- **THEN** scratch configuration precedes disabling external access
- **AND** extension loading and Python replacements remain disabled
- **AND** data registration and queries occur only after access is disabled

#### Scenario: External access cannot be disabled

- **GIVEN** an empty backend connection
- **WHEN** disabling external access fails
- **THEN** no digest stream is registered or consumed
- **AND** the connection and scratch directory are cleaned up
- **AND** only a fixed value-free error reaches the caller
