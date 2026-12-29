## ADDED Requirements

### Requirement: Value-free malformed root-flag diagnostics

When the first non-option command before the literal `--` delimiter is
`transform-execute`, `transform-approve` or `transform-batch`, malformed leading
option-shaped tokens SHALL retain the fixed invalid-transformation-arguments
diagnostic. Attached values on existing boolean runtime flags and unknown
options SHALL remain rejected with exit code 2 before source, receipt or
execution handlers. Rejected tokens and values SHALL NOT appear in stdout or
stderr. Exact or unambiguous JSON option spellings before `=` SHALL select the
existing versioned JSON error with empty stderr for these rejections. Ordinary
command-first diagnostics and literal delimiter behavior SHALL remain unchanged.

#### Scenario: An attached boolean value precedes a transformation command

- **GIVEN** an exact or unambiguous `--json` or `--debug` spelling with a fictional attached value before a registered transformation command
- **WHEN** argparse rejects the boolean assignment
- **THEN** the CLI returns the fixed transformation diagnostic with exit code 2
- **AND** the attached value is absent from both streams and no handler runs
- **AND** a JSON spelling selects one versioned JSON error with empty stderr.

#### Scenario: An unknown leading option contains a fictional canary

- **GIVEN** a fictional unknown option before a registered transformation command
- **WHEN** parsing rejects that option, with or without the JSON runtime flag
- **THEN** the fixed transformation error contains no canary in either stream
- **AND** source, receipt and execution handlers do not run.

#### Scenario: Ordinary commands and literal delimiters retain their meaning

- **GIVEN** an ordinary command using a transformation command name as a source, or a root literal `--` before that name
- **WHEN** parsing selects the error policy
- **THEN** the later name does not select transformation diagnostics
- **AND** valid runtime flags, aliases and dispatch retain existing semantics.
