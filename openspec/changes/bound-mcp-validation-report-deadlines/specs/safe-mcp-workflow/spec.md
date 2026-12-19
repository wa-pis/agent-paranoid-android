## ADDED Requirements

### Requirement: MCP Validation Report Publication Shares the Request Deadline

Generator MCP `validate_dataset` SHALL capture the original request deadline
at entry and check it cooperatively at the existing workspace preflight,
bundle verification, spec and business-report checks, validation and response
preparation boundaries. It SHALL finish preparing and checking its existing
row-free response before serializing an optional report. Report serialization
and the existing atomic publication checks SHALL use that same deadline. MCP
report publication SHALL refuse an existing destination, including one created
after preflight. Deadline checks SHALL NOT consume or reset work counters or
replace existing non-scalable limits or reviewed scalable policy.

#### Scenario: An existing phase or response preparation returns after expiry

- **GIVEN** an admitted MCP validation request for a fictional generated bundle
- **WHEN** an existing validation phase or preparation of the response completes
  after the request deadline
- **THEN** the next checkpoint refuses with the existing value-free deadline error
- **AND** no optional report is serialized or published
- **AND** a call without an output path also refuses instead of returning success

#### Scenario: Report serialization or publication expires

- **GIVEN** the response was prepared within the deadline and a report was requested
- **WHEN** report serialization or atomic publication reaches a checkpoint after expiry
- **THEN** MCP refuses without returning a successful validation response
- **AND** rollback checks the installed report's file identity before removal
- **AND** a replacement detected by that check is left in place and the tool
  returns a sanitized failure

#### Scenario: Another writer creates the report destination after preflight

- **WHEN** a file or symlink appears at the destination before atomic publication
- **THEN** MCP refuses without replacing it
- **AND** existing workspace confinement and sanitized errors still apply

#### Scenario: Validation completes within the request deadline

- **WHEN** all requested MCP validation phases and any optional write complete on time
- **THEN** the response, optional JSON report bytes and synthetic-data safety
  checks remain unchanged
- **AND** the existing work counters, validation limits and CLI behavior remain unchanged
