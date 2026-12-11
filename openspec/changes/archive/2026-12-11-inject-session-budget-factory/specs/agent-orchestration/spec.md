## ADDED Requirements

### Requirement: Explicit per-request session budget factory

Configured SQL sessions SHALL receive an explicit typed context-manager factory from trusted composition. Each open or consume work operation SHALL obtain a fresh budget capturing its current request and preserving generation, invocation and remaining session deadlines. Close SHALL NOT create a work budget. This SHALL NOT grant caller authority or change receipt, capture or publication controls.

#### Scenario: Requests change between session operations

- **GIVEN** a frozen session opened under one request
- **WHEN** another request consumes it
- **THEN** a fresh budget captures the consuming request
- **AND** no cached opening request or renewed session lifetime replaces its deadline
