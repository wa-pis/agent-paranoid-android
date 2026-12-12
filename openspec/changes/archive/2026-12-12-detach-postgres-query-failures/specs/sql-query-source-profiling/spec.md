## ADDED Requirements

### Requirement: Detached query-adapter backend failures

PostgreSQL and Trino query-source adapters SHALL convert unexpected backend
failures into the existing fixed profiling error after leaving the generic
exception handler. The resulting public error SHALL retain neither cause nor
exception context carrying driver objects. Known query policy/profile errors
SHALL keep their existing propagation behavior. Existing source authorization,
read-only work budgets, cleanup and aggregate-only profiling SHALL remain unchanged.

#### Scenario: Backend acquisition fails

- **GIVEN** a fictional driver fails during connection or source-metadata acquisition
- **WHEN** the query adapter reports the generic profiling failure
- **THEN** the public message remains fixed and cause/context are absent
- **AND** acquired cursor and connection resources are closed without a profile

#### Scenario: Known policy refusal remains distinguishable

- **GIVEN** acquisition raises a recognized query policy or profiling refusal
- **WHEN** the adapter handles the refusal
- **THEN** its existing error identity is preserved
- **AND** no retry, row read or increased resource allowance is introduced
