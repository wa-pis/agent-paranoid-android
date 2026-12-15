## ADDED Requirements

### Requirement: Trino JSON dependency boundary

The package SHALL constrain its Trino and all extras to Trino >=0.330.0,<0.336.0
and Requests >=2.32.4 while the reviewed Trino backend uses standard-library
JSON. The reviewed lock SHALL exclude orjson and preserve unrelated dependency
versions. Installed optional Requests SHALL be included in normalized manifest
dependency evidence without making it mandatory for the base package.

Spooling-capable supported clients SHALL negotiate uncompressed JSON results
to avoid their shared Zstandard decoder during concurrent queries. Pre-spooling
clients SHALL retain compatible connection arguments. Existing query concurrency
and resource limits SHALL remain unchanged; this is not a hard decoder or
wire-memory boundary against a backend that ignores protocol negotiation.

#### Scenario: Trino extra is installed

- **WHEN** a supported Trino or all profile is resolved and installed
- **THEN** the selected Trino uses standard-library JSON without orjson
- **AND** the Requests security floor applies to unlocked installations as well as the reviewed lock
- **AND** existing authentication, read-only SQL, disclosure and resource controls remain enforced

#### Scenario: Dependency constraints are widened

- **WHEN** support for Trino >=0.336.0 is proposed
- **THEN** dependency remediation and fresh compatibility evidence are required before widening the bound
- **AND** dependency-audit failures are not suppressed to admit the change

#### Scenario: Concurrent spooled query results

- **WHEN** supported spooling-capable clients execute concurrent queries
- **THEN** each request negotiates only uncompressed JSON
- **AND** ordinary conforming results decode without entering the shared compressed decoder
