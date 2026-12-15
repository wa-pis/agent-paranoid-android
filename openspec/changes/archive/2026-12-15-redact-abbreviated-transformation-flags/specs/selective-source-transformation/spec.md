## ADDED Requirements

### Requirement: Value-free transformation runtime-flag diagnostics

Public parser rejection for `transform-execute`, `transform-approve` and
`transform-batch` SHALL retain the existing fixed invalid-transformation-arguments
diagnostic when existing `--json` or `--debug` flags use accepted unambiguous
abbreviations. When the parser accepts a runtime flag, early command and error
format routing SHALL recognize the same flag meaning. Rejected argument values
SHALL NOT appear in transformation diagnostics. A requested JSON argument error
SHALL remain one versioned error document on stdout with exit code 2 and no
human stderr. Existing command acceptance, aliases, ordinary error codes and
transformation authority SHALL remain unchanged. Argument rejection SHALL occur
before source access, issuer or execution handlers.

#### Scenario: Abbreviated debug flag precedes a transformation command

- **GIVEN** an accepted unambiguous abbreviation of the existing debug flag before a registered transformation command
- **WHEN** parsing rejects a fictional argument
- **THEN** the parser reports the existing fixed transformation diagnostic with exit code 2
- **AND** the rejected value is absent from stdout and stderr.

#### Scenario: Abbreviated JSON flag selects an argument error

- **GIVEN** the parser accepts an unambiguous abbreviation of the existing JSON flag for a registered transformation command
- **WHEN** argument parsing fails
- **THEN** stdout contains one versioned invalid-arguments error document with exit code 2
- **AND** stderr is empty and the rejected value is absent from the document.

#### Scenario: Valid abbreviated flags retain command compatibility

- **GIVEN** otherwise valid arguments with an accepted runtime-flag abbreviation
- **WHEN** the public CLI dispatches parsed arguments
- **THEN** the existing command and runtime-flag meanings are retained
- **AND** arguments after `--` retain literal semantics, ambiguous abbreviations remain errors, and common-profile operation arguments pass through unchanged
- **AND** no new command, alias, approval or execution authority is introduced.

#### Scenario: Rejected transformation arguments stop before handlers

- **WHEN** the public parser rejects a transformation request with an exact or accepted abbreviated runtime flag
- **THEN** source-reading, approval-issuing and execution handlers do not run
- **AND** no receipt or output artifact is created.
