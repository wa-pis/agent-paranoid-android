## ADDED Requirements

### Requirement: Behavior-preserving application preparation

Internal application refactoring SHALL preserve public CLI/Python/MCP contracts, error and refusal ordering, deterministic seeded results, caller-owned inputs, shared invocation budgets and identity-limited publication cleanup. Private preparation SHALL NOT introduce earlier I/O, generation, budget allocation or new execution authority. Validation policy SHALL remain enforced below transport adapters.

#### Scenario: Dataset command dispatch preserves preflight

- **GIVEN** a dataset CLI command with conflicting input/output paths or invalid options
- **WHEN** the command is dispatched through private command-family handlers
- **THEN** the existing preflight rejection occurs before the downstream operation
- **AND** optional dependencies, injectable callbacks, structured output and unhandled-command behavior retain their existing contract.

#### Scenario: Effective generation parameters remain equivalent

- **GIVEN** a bounded fictional DatasetSpec and count/mode/seed/format overrides
- **WHEN** private typed preparation is used by the bundle workflow
- **THEN** the effective spec and first rejection match the existing ordered preparation
- **AND** caller spec is unchanged and no output is created or invocation budget restarted by preparation.

#### Scenario: Rule-family validation keeps safety precedence

- **GIVEN** rules with multiple invalid bindings or sensitive literals
- **WHEN** private field/row/cross-table/scenario validators are called
- **THEN** conditional-writer and total-work preflight precede family checks
- **AND** the existing first error and privacy veto remain in effect before mutation.

#### Scenario: Provider response normalization remains bounded

- **GIVEN** an offline fictional GigaChat response with invalid shape, abnormal finish or excessive UTF-8 content bytes
- **WHEN** the adapter normalizes that response
- **THEN** the existing first rejection, finish category and bounded metadata remain unchanged
- **AND** over-limit content is not parsed and backend content is absent from errors and diagnostics.
