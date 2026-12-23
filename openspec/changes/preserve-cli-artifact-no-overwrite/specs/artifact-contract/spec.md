## ADDED Requirements

### Requirement: Standalone CLI Artifact Publication Retains Explicit Overwrite Permission

Standalone `infer-spec`, `profile-csv`, `profile-example` and its
`profile-csv-folder` alias, `profile-postgres`, `profile-query`,
`discover-relationships` and `export-postgres-sql` SHALL pass the CLI's explicit
overwrite choice through destination admission to the existing atomic file
writer. Without that permission, a destination created after preflight or at
final installation SHALL be preserved with its bytes and identity unchanged.
Refusal SHALL clean the attempted writer's staged files and retain the existing
sanitized CLI error. Explicit overwrite SHALL retain the existing replacement
and budget rollback contract. Existing invocation budgets, privacy checks,
source-access policy, artifact bytes and direct-Python helper defaults SHALL
remain unchanged. This applies to every supported inferred-spec serialization
and both SQL query-profile adapters.

#### Scenario: Another writer creates an artifact after CLI preflight

- **WHEN** another writer creates a destination after successful CLI preflight without overwrite permission
- **THEN** publication fails without changing the competing bytes or inode
- **AND** no success response or staged artifact remains

#### Scenario: Another writer wins the final installation race

- **WHEN** another writer acquires the destination after the last userspace check but before installation without overwrite permission
- **THEN** the installation operation atomically refuses replacement
- **AND** cleanup preserves the competing file and removes only the attempted writer's staging

#### Scenario: Overwrite was explicitly authorized

- **WHEN** the caller supplies `--overwrite` and existing admission and budget checks allow publication
- **THEN** replacement retains the artifact bytes produced by uncontended execution
- **AND** the existing identity-aware deadline rollback remains in effect

#### Scenario: An uncontended destination remains absent

- **WHEN** publication completes within its original limits without a competing destination
- **THEN** successful results and complete artifact bytes are retained across the supported commands, formats, aliases and adapters
- **AND** distinct input artifacts remain unchanged

#### Scenario: Internal Python helpers omit overwrite

- **WHEN** an existing direct Python caller omits overwrite on a CSV/folder profile helper or the SQL file exporter
- **THEN** the previous replacement default remains compatible
- **AND** MCP, Parquet profiling, validation and generation bundles retain their existing policies
