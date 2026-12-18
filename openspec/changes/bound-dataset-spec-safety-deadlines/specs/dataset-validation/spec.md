## ADDED Requirements

### Requirement: Dataset Specification Safety Shares Its Invocation Deadline

When generation preflight, mandatory generated-data checks, dataset validation,
PostgreSQL SQL rendering, scalable admission, tiled generation or streaming CSV
runs a dataset specification safety scan, the system SHALL use the already
active invocation budget. The scan SHALL cooperatively check entry, completion,
entity and field traversal and each nested privacy rule, category, masked
pattern and exact DECIMAL candidate. It SHALL refuse an expired result before
continuing safety traversal or downstream work. Safety scans SHALL NOT consume
deterministic rule-work units or reset either allowance. A local scalable bundle
workflow SHALL use the same policy budget for early specification admission
and writer admission.

#### Scenario: An expired budget cannot admit a scan
- **GIVEN** a covered caller's invocation budget has already expired
- **WHEN** specification safety validation starts
- **THEN** it rejects even an empty traversal without reaching downstream work.

#### Scenario: Expiry prevents the next classification
- **GIVEN** a fictional spec has several fields or metadata candidates
- **WHEN** the original deadline expires during classification
- **THEN** the scan refuses at the next checkpoint before inspecting another candidate
- **AND** the error contains no candidate value.

#### Scenario: The final detector cannot return after expiry
- **GIVEN** only the last candidate remains
- **WHEN** the deadline expires in its classifier
- **THEN** the scan rejects even if that candidate would otherwise pass or fail privacy validation.

#### Scenario: Spec safety remains mandatory where it was mandatory
- **GIVEN** optional privacy reporting is disabled during generation
- **WHEN** the deadline expires in the mandatory post-solve specification scan
- **THEN** the original deadline still blocks the generated result.

#### Scenario: Sufficient time preserves existing decisions
- **GIVEN** the same specification and enough time for its scan
- **WHEN** a caller supplies its invocation budget
- **THEN** accepted specifications and sanitized privacy diagnostics stay unchanged
- **AND** the scan spends no rule-work units.

#### Scenario: Early scalable admission respects the MCP request
- **GIVEN** a scalable generation request has an active MCP deadline
- **WHEN** the deadline expires in the early admission scan before writer setup
- **THEN** the request fails at that scan without inspecting another candidate or creating an output.

#### Scenario: Local scalable admission reuses the original deadline
- **GIVEN** local scalable generation has a one-second policy budget and early admission uses 0.6 seconds
- **WHEN** classification of the writer admission scan's last candidate uses another 0.6 seconds
- **THEN** the writer rejects the expired result before checking output capacity or creating a staging directory
- **AND** the writer does not start a new allowance.
