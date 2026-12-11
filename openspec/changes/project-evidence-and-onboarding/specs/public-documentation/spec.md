## ADDED Requirements

### Requirement: Discoverable evidence and relational onboarding

Public documentation SHALL link a runnable fictional three-table workflow,
performance evidence, a bounded external-review scope and a measurable pilot
scorecard. It SHALL distinguish local checks from independent audits, real pilots
and release acceptance, without weakening runtime safety guarantees.

#### Scenario: A reader evaluates the product from README

- **WHEN** a reader follows the relational example and evidence links
- **THEN** the example checks both generated foreign keys and business formulas
- **AND** the regression independently validates decoded saved rows and rejects a broken formula
- **AND** measured workloads and unmeasured capabilities are explicit.

### Requirement: Separate repository and distribution footprint

Footprint documentation SHALL distinguish Git history, generated documentation
artifacts and built Python distributions, and SHALL NOT infer installed size
from GitHub repository size or rewrite history as part of diagnosis.

#### Scenario: Documentation archives dominate large historical objects

- **WHEN** reachable objects and local build artifacts are measured
- **THEN** reports label raw object totals separately from packed Git sizes
- **AND** the current deployment policy is checked before recommending a workflow change.

### Requirement: Executable target ETL rehearsal

The fictional related-table guide SHALL provide a local in-memory target-load
rehearsal with enforced foreign keys and business checks, bounded bundle reads
and value-free result summaries. It SHALL distinguish rehearsal from a real
participant pilot and SHALL NOT connect to an external source database.

#### Scenario: Generated fictional CSVs are imported into the target

- **WHEN** the documented rehearsal runs on the generated three-table fixture
- **THEN** exact row counts import and four invalid target mutations are rejected
- **AND** corrupted input cases return fixed CLI failures without values
- **AND** the in-memory target is closed without persisting a database.

### Requirement: Candidate container gate retains fixed system packages

All container targets SHALL install the fixed Bookworm glibc and util-linux
packages from the common runtime base and SHALL fail if the required versions
are unavailable. Security scans and the non-root runtime SHALL remain enabled.

#### Scenario: Candidate preparation discovers fixed system-package alerts

- **WHEN** the candidate container gate reports CVE-2026-53613 or CVE-2026-136270
- **THEN** all affected installed binaries are pinned and checked at fixed versions
- **AND** amd64 and ARM64 targets pass existing health and vulnerability gates.
