## ADDED Requirements

### Requirement: Validation Report Publication Retains Explicit Overwrite Permission

When local ordinary or scalable dataset validation requests a report file,
the artifact helper SHALL pass the same explicit overwrite choice through
destination preflight and the existing atomic JSON writer. Without overwrite
permission, publication SHALL refuse an existing destination, including one
created after preflight or at the final installation operation. It SHALL
preserve that competing file's bytes and identity and clean up its own staged
artifacts. Refusal SHALL use the existing sanitized error boundary. Explicit
overwrite SHALL retain the existing replacement and identity-aware rollback
contract. The same original report deadline and work allowances SHALL remain
in effect. These requirements apply to CSV, JSON and Parquet bundles under
both validation policies; input artifacts SHALL remain unchanged.

#### Scenario: Another writer creates the report after preflight

- **WHEN** a competing report is created after successful destination preflight and overwrite was not authorized
- **THEN** publication fails without replacing or deleting that competing file
- **AND** no success result or staged report remains

#### Scenario: Another writer creates the report during serialization

- **WHEN** a competing report is created during JSON report serialization without overwrite authorization
- **THEN** the existing atomic writer refuses publication and preserves the competing bytes and inode
- **AND** the error discloses no row values, report contents or destination path

#### Scenario: A competing report wins the final installation race

- **WHEN** a destination is acquired by another writer after the final userspace check but before report installation without overwrite authorization
- **THEN** the installation operation atomically refuses replacement
- **AND** cleanup removes only the attempted writer's staged artifacts and preserves the competing report

#### Scenario: Overwrite is explicitly authorized

- **WHEN** the caller explicitly authorizes report overwrite and the existing admission and deadline checks permit publication
- **THEN** publication retains the existing replacement behavior and report bytes
- **AND** late publication retains the existing identity-aware rollback behavior

#### Scenario: The report destination remains absent

- **WHEN** validation and report publication finish on time without a competing destination
- **THEN** ordinary and scalable CSV, JSON and Parquet validation retain their report bytes and CLI results
- **AND** no-output validation, MCP publication and recovery retain their existing behavior
