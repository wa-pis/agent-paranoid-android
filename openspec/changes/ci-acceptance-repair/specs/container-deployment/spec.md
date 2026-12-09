## ADDED Requirements

### Requirement: Security package revision floor

Runtime image builds SHALL accept available newer Bookworm security revisions
of PCRE2 while enforcing the fixed minimum version and retaining vulnerability
scanning without package exclusions. Builds SHALL apply available Bookworm
updates to installed base-image packages before scanning.

#### Scenario: An older fixed revision leaves the package repository

- **GIVEN** Bookworm offers a newer fixed PCRE2 revision
- **WHEN** a runtime image is built
- **THEN** the available revision is installed
- **AND** a build-time version comparison enforces the fixed minimum
- **AND** release-blocking vulnerability scanning remains enabled
