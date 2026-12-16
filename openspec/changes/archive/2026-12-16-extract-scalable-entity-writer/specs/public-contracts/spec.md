## ADDED Requirements

### Requirement: Scalable entity writing has one internal owner

Scalable per-entity CSV/JSON/Parquet writing SHALL have one lower internal owner
separate from bundle coordination. The coordinator SHALL retain the existing
public entry point, task/process scheduling, invocation-budget creation,
metadata/report/manifest production and identity-bound publication/rollback.
The writer SHALL receive the original budget and explicit batch/resource
inputs, preserve cumulative accounting and progress across entities, and close
active iterators and format resources on success or failure. It SHALL NOT
import its coordinator or CLI/MCP/workflow composition back. Public signatures,
seeded dataset bytes, mandatory privacy/validation, limits, callback ordering,
relationship evidence and publication behavior SHALL remain unchanged. This
internal extraction does not establish a new public API, capacity, hard CPU/RSS
preemption or crash-durability guarantee.

#### Scenario: An entity streams in a supported format

- **WHEN** independent or relational scalable generation writes CSV, JSON or Parquet
- **THEN** the extracted writer retains original row order, formatting, checks and counts
- **AND** seeded dataset contents and public results match the prior coordinator

#### Scenario: Multiple entities share invocation state

- **WHEN** later entities consume further batches
- **THEN** time, memory, output/temp bytes, relationship metrics and progress use the original cumulative state
- **AND** no budget or per-batch statistics accumulation is restarted or regrouped

#### Scenario: Writing fails after workers start

- **WHEN** a batch check, write, cancellation or resource limit aborts an active entity
- **THEN** the active iterator closes and children and format resources are released
- **AND** owned staging is cleaned while previous or unrelated output remains protected

#### Scenario: Publication and completed notification run

- **WHEN** every entity succeeds and the bundle reaches publication
- **THEN** the coordinator retains metadata order, existing overwrite/identity rollback and post-commit completion notification
- **AND** a failing completed notification retains the already committed output

#### Scenario: Existing internal override hooks are exercised

- **WHEN** tests override the coordinator's JSON row cap, limited-writer method or invocation-budget factory
- **THEN** the same live policy/class/budget reaches entity writing
- **AND** the lower writer has no reverse composition dependency
