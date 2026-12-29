# dataset-capacity Specification

## Purpose
Define explainable storage/time forecasts and explicit resource-bounded, deterministic scalable generation without source-data reuse.

## Requirements

### Requirement: Explainable storage forecasts

The system SHALL forecast per-entity and total file bytes for CSV, JSON and
Parquet with explicit settings, low/expected/high values, method, confidence
and assumptions. It SHALL distinguish logical database payload from optional
engine-specific base-table storage and exclude indexes and auxiliary storage.
Unknown physical layouts SHALL be reported as unknown, not as CSV size.

#### Scenario: Compare output formats without generating a dataset

- **GIVEN** a reviewed typed specification, row counts and encoding settings
- **WHEN** the caller requests estimates without calibration
- **THEN** the system returns format-specific ranges and DB payload assumptions
- **AND** it creates no generated dataset and exposes no source rows.

#### Scenario: Unknown database storage model

- **GIVEN** unsupported engine types or insufficient layout information
- **WHEN** database size is estimated
- **THEN** the system identifies the missing assumptions and unknown physical size
- **AND** retains only estimates it can support.

### Requirement: Evidence-based duration forecasts

The system SHALL estimate end-to-end time with stage costs and uncertainty
using applicable measured evidence or explicitly report insufficient evidence.
Synthetic calibration SHALL be opt-in, bounded, isolated from generation random
streams and publication, and SHALL not expose generated or source rows.

#### Scenario: Fresh machine with no calibration

- **GIVEN** no compatible benchmark or calibration evidence
- **WHEN** the caller asks how long generation will take
- **THEN** the result reports unavailable or low-confidence time with reasons
- **AND** offers bounded calibration without claiming a precise duration.

#### Scenario: Calibrated generation

- **GIVEN** relevant local calibration and matching engine/spec/settings
- **WHEN** a larger dataset is planned and generated
- **THEN** the estimate includes generation, checks, validation and writing
- **AND** observed progress does not report completion before final publication.

### Requirement: Explicit large-dataset budgets

The system SHALL support an explicit reviewed generation policy capable of
750,000 rows with 25 columns, subject to finite memory, cells, output, temporary
disk and time budgets. It SHALL preserve conservative unattended defaults,
separate read-only database budgets and independent actual resource accounting.

#### Scenario: Default row cap would block requested scale

- **GIVEN** a request for 750,000 rows exceeding the default generation cap
- **WHEN** the user plans a large run
- **THEN** the system identifies the limiting budget and accepts an explicit
  bounded large-run policy through the public interface
- **AND** never silently raises budgets or approves the run.

#### Scenario: Reviewed settings change

- **GIVEN** an approved plan
- **WHEN** counts, semantics or accepted resource policy change
- **THEN** previous approval cannot authorize the changed plan
- **AND** volatile ETA updates alone do not invalidate approval.

### Requirement: Distinct deterministic scalable generation

The scalable engine SHALL create fresh synthetic rows with exact requested
counts and declared uniqueness, independent of worker count and batch size.
It SHALL preserve relationships, business rules, privacy and source-reuse checks.
The first engine SHALL explicitly reject related/global-rule workloads and
unsupported modes before generation, retaining the bounded legacy path.
Legacy engine seed behavior SHALL remain available and unchanged; manifests
SHALL record engine/version and execution policy.

#### Scenario: Different worker counts

- **GIVEN** a scalable-engine spec with a unique synthetic key and explicit seed
- **WHEN** it is generated with one, two or four workers and different batch sizes
- **THEN** logical rows and ordering are identical with no overlapping key ranges
- **AND** no completed batch is duplicated to reach the target count.

#### Scenario: Impossible distinctness

- **GIVEN** requested unique rows or keys exceed available domain capacity
- **WHEN** the plan is checked or generation reaches a bounded feasibility limit
- **THEN** the system returns an actionable constraint error
- **AND** does not publish duplicates or retry without a bound.

### Requirement: Bounded parallel execution and publication

Parallel execution SHALL cap workers and in-flight batches, enforce shared
budgets and preserve atomic publication. Unsupported global constraints SHALL
use a bounded safe fallback or be rejected explicitly before output publication.

#### Scenario: Worker failure or budget exhaustion

- **GIVEN** an active large dataset run
- **WHEN** a worker fails, cancellation occurs or a resource budget is exhausted
- **THEN** children are stopped and reaped, staging is cleaned or safely recoverable
- **AND** no partial final dataset is published or existing output overwritten.

### Requirement: Failed scalable publication cleanup

The scalable bundle workflow SHALL capture its original staging-directory
identity before publication. If no-overwrite publication raises after renaming
that directory to the destination and before publication returns, cleanup SHALL
remove the destination only while it retains the captured identity. Cleanup
SHALL preserve a replacement destination directory or symlink and its target.
The existing overwrite rollback SHALL remain unchanged. An exception from the
completed-progress callback after successful publication SHALL retain the
committed output. Existing generation, validation, privacy, resource and source
controls SHALL remain enforced. This exception cleanup SHALL NOT establish a
power-loss durability or automatic recovery guarantee.

#### Scenario: No-overwrite publication fails after rename

- **GIVEN** a bounded fictional scalable bundle and a destination retaining the original staging identity
- **WHEN** no-overwrite publication renames the staging directory and then fails before returning
- **THEN** the workflow reports the failure and removes its owned destination
- **AND** after the underlying failure is resolved the same specification and seed can retry at that path without overwrite.

#### Scenario: Failed publication destination is replaced

- **GIVEN** the destination has been replaced by another directory or a symlink after the original staging identity was captured
- **WHEN** failed no-overwrite publication cleanup runs
- **THEN** the replacement and any symlink target remain unchanged
- **AND** cleanup does not delete or follow the replacement as if it were the original staging directory.

#### Scenario: Overwrite publication fails after rename

- **GIVEN** an existing fictional bundle and an explicit overwrite request
- **WHEN** replacement publication fails after renaming the new staging directory
- **THEN** the existing publication rollback retains or restores the previous bundle
- **AND** the new no-overwrite cleanup does not alter that rollback.

#### Scenario: Completed progress callback fails after commit

- **GIVEN** scalable publication has returned successfully with or without overwrite
- **WHEN** the completed-progress callback raises
- **THEN** the callback error propagates and the committed new bundle remains
- **AND** failed-publication cleanup does not roll back that successful commit.

### Requirement: Measured performance and forecast acceptance

The change SHALL provide reproducible synthetic accuracy and performance
evidence using the matrix and thresholds in design.md, including 750,000
distinct rows with 25 columns on recorded multicore hardware. User-reported
20-minute timing SHALL remain identified as unverified until reproduced.

#### Scenario: Performance acceptance

- **GIVEN** baseline and optimized runs on the same recorded reference host
- **WHEN** benchmark acceptance is evaluated
- **THEN** evidence includes repeated end-to-end timings, 1/2/4-worker results,
  actual output bytes, forecast errors and process-tree memory
- **AND** unmet targets are reported rather than marked complete.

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
