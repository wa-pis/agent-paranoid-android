## ADDED Requirements

### Requirement: Bounded reproducible capacity evidence

Capacity reports SHALL record explicit experimental row/cell/output/time and RSS
monitor budgets, source fingerprints, dependencies, all attempts and exact
within-engine CSV reproducibility. Budget rejections SHALL NOT be described as
successful generation. Production defaults and mandatory checks SHALL remain.

#### Scenario: Flat workloads are measured across worker counts

- **WHEN** the experiment runs at the accepted sizes with 1/2/4 streaming workers
- **THEN** all successful repeats and worker counts reproduce each engine's CSV hashes
- **AND** reports retain API timing, sampled concurrent process-tree RSS and artifact audits
- **AND** requests exceeding the declared row budget are rejected before worker creation.

### Requirement: Separate relational correctness and timing evidence

Relational reports SHALL separate preparation, generation and independent saved-row
audit, validate business rules and both foreign keys, and state memory methodology
and the lack of order-total reconciliation against item sums.

#### Scenario: The bundled three-table fixture is measured

- **WHEN** the fixture runs in fresh serial processes at the declared bounded sizes
- **THEN** saved CSV hashes repeat, all required checks pass and a broken line total is rejected
- **AND** temporary outputs are removed and failed attempts retain value-free error types.
