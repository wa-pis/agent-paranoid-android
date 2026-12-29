## ADDED Requirements

### Requirement: Seed-aware identifier metadata widths

Metadata forecasts SHALL account for the effective specification seed and
identifier domain when estimating generated identifier text width, including
bounded pools and effective load counts. They SHALL use bounded arithmetic
without generating rows. Uncertainty ranges and actual execution limits SHALL
remain independent. Reports SHALL distinguish estimator revisions and old
calibration cache identities SHALL NOT be reused across revisions.

#### Scenario: Known seed and finite identifier interval

- **GIVEN** a typed spec with a nonnegative seed and finite identifier counts
- **WHEN** metadata-only storage is estimated
- **THEN** the identifier width follows the existing synthetic key algorithm
- **AND** no source/generated rows or output artifacts are created.

#### Scenario: Revised estimator and old numeric calibration cache

- **GIVEN** a cache bound to the earlier estimator revision
- **WHEN** calibration is requested with the revised estimator
- **THEN** the old cache is not reused as a matching measurement
- **AND** old report documents remain readable.
