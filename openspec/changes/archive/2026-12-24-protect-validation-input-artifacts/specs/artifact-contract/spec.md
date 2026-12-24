## ADDED Requirements

### Requirement: Standalone validation reports preserve input artifacts

For ordinary and scalable local dataset validation with a report destination,
the artifact boundary SHALL reject a destination that resolves to, or shares
existing-file identity with, the explicit DatasetSpec, optional external
business-rule file or any existing top-level bundle entry, even with explicit
overwrite. Bundle comparisons SHALL stream under the original report deadline
without resetting it or charging rule-work units. Collision errors SHALL omit
paths and input contents. Rejection SHALL preserve input bytes and identities
and create no staged or final report.

#### Scenario: Explicit overwrite targets an input or its alias

- **GIVEN** a valid fictional ordinary or scalable bundle
- **WHEN** the report targets the spec, data, manifest, existing report or another bundle entry, directly or through a symlink/hardlink alias
- **THEN** validation refuses publication and all input bytes and identities remain unchanged
- **AND** the scalable bundle remains independently verifiable

#### Scenario: External business rules are protected

- **GIVEN** validation using an external business-rule file
- **WHEN** the report aliases that file with explicit overwrite
- **THEN** the existing collision check refuses and preserves the rules and bundle

#### Scenario: A distinct report retains existing behavior

- **GIVEN** a report path that aliases no existing validation input
- **WHEN** validation writes a new report or explicitly overwrites an unrelated external report
- **THEN** report bytes, successful CLI status and existing deadline/publication policy are retained
- **AND** a new ordinary in-folder report remains supported
- **AND** an existing unrelated report is preserved when overwrite is omitted

#### Scenario: Validation returns no local report file

- **WHEN** the local artifact helper is called without a report destination
- **THEN** no report-input inventory is performed and validation retains its original behavior
- **AND** MCP retains its separate workspace-confined publication policy

#### Scenario: An input path cannot be resolved safely on a supported Python

- **GIVEN** a symlink loop that raises a path-bearing resolution error
- **WHEN** report-input admission compares that path
- **THEN** the CLI refuses with a value-free filesystem error and no report is created
- **AND** existing input bytes and identities remain unchanged
