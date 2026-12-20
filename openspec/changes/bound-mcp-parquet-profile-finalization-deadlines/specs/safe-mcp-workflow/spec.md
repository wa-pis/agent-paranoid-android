## ADDED Requirements

### Requirement: MCP Parquet Profile Finalization Shares Its Invocation Deadline

After the existing Parquet adapter returns, Generator MCP `profile_parquet`
SHALL use its captured invocation budget for schema-name classification, the
completed-profile safety scan and profile publication. It SHALL
check before and after each schema-name classifier and after building the
metadata response summary before serializing the profile. It SHALL check
again after JSON serialization before entering the bounded writer and retain
the existing no-overwrite atomic publication checks. These checkpoints SHALL
NOT consume or reset work counters or change adapter limits.

#### Scenario: An existing safety classifier or profiling phase returns after expiry

- **GIVEN** a bounded fictional Parquet file with several named fields
- **WHEN** the adapter or an existing schema-name or completed-profile safety
  classifier returns after the captured deadline
- **THEN** the next checkpoint refuses before processing another name, field
  or artifact phase
- **AND** MCP returns its existing value-free deadline error and publishes
  no profile

#### Scenario: Summary or JSON serialization returns after expiry

- **WHEN** response summary construction or JSON serialization returns after expiry
- **THEN** the next checkpoint refuses before serialization or the bounded
  text writer respectively
- **AND** the request publishes no profile

#### Scenario: Finalization completes within the deadline

- **WHEN** a supported workspace Parquet request completes on time
- **THEN** the metadata response and profile JSON bytes remain unchanged
- **AND** schema-name privacy checks, unknown evidence, no-overwrite
  publication and workspace confinement retain their existing behavior
