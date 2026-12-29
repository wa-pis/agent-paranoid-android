## ADDED Requirements

### Requirement: Capacity calibration has one internal owner

Opt-in synthetic capacity calibration SHALL have one lower internal owner,
separate from public spec-safety/schema admission and pure capacity forecasting.
The public coordinator SHALL retain its signature, original order of checks,
initial budget findings and no-calibration behavior. Calibration SHALL receive
typed original inputs and an explicit findings callback at the original cache
hit and extrapolation positions. It SHALL preserve bounded sample/cache/process
policy, metadata-only results, unsupported reasons, exception/cleanup behavior
and existing estimation semantics. The lower owner SHALL NOT reverse-import
its public coordinator or CLI/MCP/agent composition. The original module child
entry SHALL remain compatible through the same worker-function alias. This
internal extraction establishes no new public API, capacity or hard-resource
guarantee and SHALL NOT read source rows or publish a user dataset.

#### Scenario: Metadata forecast requires no calibration

- **WHEN** a caller requests an estimate without opt-in calibration
- **THEN** safety/schema checks and pure forecasting retain their original order
- **AND** no calibration cache, child or sample directory is created

#### Scenario: A local cache is reused

- **WHEN** bounded untrusted cache data passes the existing key, age and identity checks
- **THEN** only existing numeric measurements and allowed stage names are reused
- **AND** cached names, free-form metadata and foreign-artifact overwrite authority are not accepted

#### Scenario: Calibration is not admitted

- **WHEN** sample bounds fail or a workload is unsupported
- **THEN** the original exception or unknown-duration reason is retained at the original point
- **AND** no child, broader source access or increased allowance is introduced

#### Scenario: A bounded child completes or fails

- **WHEN** calibration starts its isolated synthetic child or it fails or is interrupted
- **THEN** argv, sample copy, request deadline, finite resource settings and error policy remain unchanged
- **AND** temporary files and active child resources follow the original cleanup behavior without user-dataset publication

#### Scenario: Measurements are extrapolated

- **WHEN** supported independent or relational samples return measurements
- **THEN** original effective counts, arithmetic order, uncertainty, stages and assumptions are retained
- **AND** results and cache shape match under controlled measurement inputs

#### Scenario: Worker entry and ownership are checked

- **WHEN** the existing module subprocess entry or public CLI/MCP/Python consumer executes
- **THEN** the original child entry resolves to the same moved worker and public contracts remain unchanged
- **AND** architecture checks enforce one calibration owner with no reverse composition imports
