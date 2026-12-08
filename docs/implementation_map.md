# Implementation Map

This is a map of the codebase for the domain-agnostic generator.

## Core Models

`src/test_data_agent/core/`

- `field.py`
  Field types and field profile/spec metadata.

- `entity.py`
  Entity/table profile and generation spec.

- `relationship.py`
  Relationship metadata with `confidence` and `status`.

- `constraint.py`
  Formula, temporal, conditional, and aggregate constraint metadata.

- `dataset.py`
  Top-level `DatasetProfile` and versioned `DatasetSpec` contract validation.

- `privacy.py`
  Conservative content classification, shared name words/risk and fixed signal
  reasons. Bounded source-scalar checks protect category and numeric-summary
  inputs; the raw generated-value API retains strict existing behavior. Signal
  reasons carry no matched value.

- `semantics.py`
  Pure column semantic evidence and name-token resolution. Receives
  signal reasons, retains counts only, requires context for weak semantics and
  leaves privacy enforcement to the existing safety policy. Existing aggregate
  adapters reuse the policy with validated weights and full non-null coverage.

`safety.py` applies profile/spec safety below transports for every source label;
source provenance cannot authorize exact sensitive numeric summaries. Legacy
adapters suppress those summaries while retaining safe shape/mask/identifier
metadata. Explicit reviewed specification scaling keeps its existing contract.

## Profiling

`src/test_data_agent/profiling/`

- `schema_profiler.py`
  Streams a folder of CSV files and infers entities, fields, primary-key
  candidates, null ratios, types, sensitivity, distributions, and
  identifier-like columns without keeping the full dataset in memory. Keeps
  small distinct sets and hands an entity above 1,000,000 tracked fingerprints
  to the optional DuckDB path without reopening the source.

- `duckdb_distinct.py`
  Owns the optional local exact-distinct I/O boundary: bounded lazy Arrow
  batches of one-time keyed digests, fixed internal SQL, native deadlines,
  private bounded spill and value-free cleanup/error handling. It receives no
  source values or field names and returns only per-field counts.
  Single-file, byte-snapshot and row-digest CSV entry points reuse this same
  boundary and shared 1,000,000-fingerprint handoff default; they do not reopen
  the source or retain the former single-file uniqueness ceiling.

- `cache.py`
  Stores and loads safe profile JSON for large local CSV folders. The cache is
  metadata-only and keyed by file names, sizes, and modification times.
  Current format 9 invalidates earlier sensitivity/name-risk inference.

- `relationship_profiler.py`
  Infers parent/child relationships by checking whether child identifier values
  are contained in parent key candidates.

- `constraint_miner.py`
  Infers formula, temporal, conditional required, and aggregate mapping
  constraints.

## Generation

`src/test_data_agent/generation/`

- `planner.py`
  Converts a `DatasetProfile` into a reviewable `DatasetSpec`.

- `entity_generator.py`
  Generates synthetic rows per entity from distributions and seed, then runs
  post-solve privacy and type checks before returning a dataset.

- `tiled_generator.py`
  Generates fixed logical tiles with versioned RNG/Faker streams and absolute
  row indices; worker scheduling does not own seed semantics.

- `semantic_provider.py`
  Isolates optional synchronous semantic providers behind a fixed deadline,
  verifies same-request replay, and restricts string output to the
  `synthetic_` namespace.

- `constraint_solver.py`
  Reconciles rows after initial generation:
  foreign keys, formulas, temporal ordering, conditional required fields, and
  aggregate mappings.

## Parallel Generation Adapter

`src/test_data_agent/adapters/parallel_generation.py` owns the explicit Python
`generate_dataset_parallel` API and `ParallelGenerationPolicy`. It snapshots the
specification, bounds workers/in-flight tiles/rows/cells/time, manages spawned
processes and cancellation, then invokes existing global solving and validation.
It returns a complete in-memory dataset and does not publish files or modify
CLI/MCP approval or manifest contracts. See [parallel generation](how-to/parallel-generation.md).
Its private ordered tile visitor is also used by the benchmark-only
`scripts/streaming_generation.py`; consumers validate candidate batches before
I/O. `src/test_data_agent/io/streaming_csv.py` also consumes that visitor for
explicit eligible CSV bundle exports through `generate_dataset_bundle` and
`generate --stream-csv`. It owns batch validation, global key/count checks and
standard-library CSV writing; `io/workflows.py` retains atomic bundle publication
and legacy fallback for relationships or business rules. No optional backend
dependency, source-profile route or MCP execution route is introduced.

Generation, validation and eligible explicit specification streaming depend on
`DatasetSpec`, not the source adapter that inferred it. Source-profile,
review/approval and MCP opt-in boundaries remain in place.

## Source Adapter Evidence

`adapters/csv_file.py`, `csv_folder.py`, `parquet_dataset.py`, `trino_profile.py`,
`json_profile.py` and `legacy_profile.py` normalize supported inputs into common
typed profiles/specifications. File/folder/snapshot CSV paths inspect streamed
values; PostgreSQL/Trino table/query paths forward existing authorized aggregate
evidence; Parquet uses only metadata and native Arrow type predicates. Missing
content evidence is not replaced with additional row reads. Legacy and typed
JSON use the same safety boundary, including custom source labels.

Complete CSV counts carry `unique_ratio_kind: exact`; older single-CSV payloads
default to `unspecified`. Legacy adaptation preserves the kind, and lower-bound
counts cannot nominate primary keys or create fixed identifier pools. Only
older non-exact CSV metadata retains its historical 99,999 censor treatment.

## Selective Transformation Preparation (Private)

`src/test_data_agent/core/transformation_policy.py` validates reviewable
per-field behavior decisions and field coverage. `transformation_mapping.py`,
`transformation_csv.py`, and `transformation_yaml.py` validate inline/CSV
mapping declarations and restricted policy serialization. These parsers do not
authorize source-value preservation or transform rows.

`src/test_data_agent/io/mapping_snapshot.py`, `mapping_loader.py`,
`behavior_policy_files.py`, and `transformation_source.py` read bounded local
mapping, policy, and CSV-source byte snapshots. The core
`transformation_snapshot.py` and `transformation_approval.py` bind those exact
bytes and reviewed material. `io/transformation_receipt.py` handles a private
local interactive confirmation receipt; a receipt alone is not execution
permission. There is no public CLI/MCP source-preserving execution path yet.

## Validation

`src/test_data_agent/validation/`

- `schema_validator.py`
  Checks generated rows match entity fields and field types.

- `relationship_validator.py`
  Checks child foreign keys point at generated parent keys.

- `constraint_validator.py`
  Checks formulas, temporal ordering, conditional required rules, and aggregate
  mappings.

- `reconciliation.py`
  Combines validation sections into a single report.

## CLI

`src/test_data_agent/cli.py`

Owns the stable `main` entry point, application dispatch, provider loading,
and doctor execution.

`src/test_data_agent/cli_parser.py`

Owns reusable argparse behavior, numeric argument validation, recovery hints,
structured parser-error rendering, and registration of every public CLI
command.

`src/test_data_agent/cli_presenter.py`

Owns shared human and JSON error rendering, validation-result output and exit
codes, bounded review-first agent presentation, and utility command output.

`src/test_data_agent/cli_contract.py`

Owns versioned machine-readable CLI errors and the typed doctor result passed
between diagnostics and presentation.

Public dataset-oriented commands:

- `profile-example`
- `infer-spec`
- `generate` with a YAML or JSON `DatasetSpec`
- `validate` with a YAML or JSON `DatasetSpec` and output folder
- `generate-from-example`
- `agent-plan`
- `agent-review`
- `agent-advise`
- `agent-approve`

- `profile-csv`
- `generate-from-csv`

## Database Configuration

`src/test_data_agent/postgres_config.py` and
`src/test_data_agent/trino_config.py` own environment parsing, credential-free
JDBC-style URL normalization, deterministic component-conflict checks,
typed exact/table-wildcard column selectors, allowlists, and resource budgets.
They discard the input URL before returning
the existing typed Python client configuration. `postgres_client.py` and
`trino_client.py` remain unaware of JDBC syntax; Trino receives only validated
allowlisted catalog/schema defaults.

`postgres_profiler.py` and `trino_profiling.py` expand qualified column
wildcards through bounded table metadata into immutable deterministic explicit
snapshots. Query builders receive only validated concrete identifiers; local
value policy remains a separate exact-field boundary.

`sql_query_source.py` owns the typed local query request, bounded stable file
read, strict PostgreSQL/Trino AST subset, physical table/column authorization,
explicit wildcard expansion, and source-free fingerprint. The paired
`sql_query_profiling.py` and `sql_query_adapters.py` modules perform no-row
derived schema inspection and aggregate-only virtual profile composition
through the existing clients and budgets. They expose no query-row result.
Query-source policy `1.1` binds sensitive input provenance to aliases and
supported expressions, rejects unsafe local categories before value queries,
and includes the policy version in the source-free fingerprint.

## Trino MCP

`src/test_data_agent/mcp_trino_transport.py`

Owns optional FastMCP loading, server construction, ordered tool registration,
and audit wrapping. It receives an allowlisted collection of application
services and does not own SQL validation or database policy.

`src/test_data_agent/mcp_trino_server.py`

Safe Trino tools are read-only and return compact metadata. In addition to
table and column profiles, the server exposes aggregate-only consistency
profiling for foreign keys, temporal ordering, formulas, conditional rules, and
aggregate mappings. These tools return counts, residuals, `confidence`, and
`status`; they do not return source rows.

## Generator MCP

`src/test_data_agent/mcp_generator_transport.py`

Owns optional FastMCP loading, server construction, ordered tool registration,
and audit wrapping. It receives workspace-bounded application services and
does not own path, payload, profile, or generation safety policy.

`src/test_data_agent/mcp_generator_server.py`

Workspace-bounded tools profile CSV metadata, infer a DatasetSpec from a safe
file or inline MCP payload, generate/export fresh synthetic datasets, and
validate generated bundles. Generation and export accept strict, bounded
business-rule files or inline payloads. Tool responses contain summaries and
artifact paths, not rows. `src/test_data_agent/safety.py` and
`src/test_data_agent/rules/contract.py` reject unsafe sensitive distributions,
rule literals, workspace path escapes, and exact source CSV row reuse.

`plan_dataset` gives AI clients one review-first entry point for a workspace
CSV file, CSV folder, or safe profile. It delegates to the same agent state
machine used by the CLI; `plan_trino_dataset` provides the parallel handoff for
safe inline Trino profiles.

Generation bundles include `generation_manifest.json` for reproducibility and
provenance auditing. Rule-driven bundles also include a rule fingerprint and
compact business-validation summary.

## Agent Orchestration

`src/test_data_agent/agent.py`

The agent layer is a review-first state machine over existing deterministic
workflow helpers. `agent-plan` writes safe profile metadata, a reviewable
`DatasetSpec`, and an agent plan. It intentionally stops before generation.
`agent-status` computes the current effective-spec fingerprint.
`agent-review` builds a typed metadata-only checklist from the current spec,
including privacy flags and field generation metadata but no distribution
values or rows.
`agent-advise` lazily loads an optional provider adapter, validates its
structured proposal through the provider-neutral contract, updates the pending
spec, and requires another review.
`agent-approve` requires that exact reviewed fingerprint, verifies the stored
safe profile, generates synthetic data, validates it, runs source-row reuse
checks for CSV sources, and writes the generated bundle plus an approval
receipt. The generated bundle includes `agent_completion.json`.
`agent-recover` revalidates that checkpoint, profile/spec fingerprints,
manifest, rows, validation report, and source-row non-reuse before publishing
missing result metadata. It never calls generation.

`src/test_data_agent/advisor.py`

The provider-neutral model boundary fingerprints safe metadata and the
baseline `DatasetSpec`, validates structured proposals, preserves core-owned
safety settings, and performs no generation. `advise_agent_workspace` persists
the validated exchange as `advisor_review.json`, atomically updates the pending
spec, and leaves generation behind the existing fingerprint approval gate.
`build_agent_advisor_request` and `apply_agent_advisor_proposal` expose the
same boundary to external model clients through structured JSON without a
provider SDK. `AdvisorExchange` adds immutable trusted instructions and the
generated proposal schema while keeping the request explicitly untrusted.
`ExchangeDatasetAdvisor` adapts an application-owned structured-output client
to `DatasetAdvisor`, passes a defensive exchange copy, and validates the
untrusted response against the original fingerprint-bound request.

`src/test_data_agent/providers/openai.py`

Maps the safe exchange to the optional OpenAI Responses API adapter.

`src/test_data_agent/providers/gigachat.py`

Maps the same safe exchange to one bounded non-streaming strict-schema request
through the official `gigachat` SDK. It owns GigaChat authentication, fixed
verified-TLS endpoints, request/response budgets, redacted failures, and local
field-label restoration. It has no source, workspace, generation, approval,
database, SQL, or MCP authority.

`examples/reference_agent.py`

The runnable application-layer example composes planning, the exchange
adapter, status inspection, exact-fingerprint approval, deterministic
generation, and validation. Its baseline stand-in performs no network call,
and the command never auto-approves or returns rows. With the optional
`openai` extra, `test_data_agent.providers.openai.OpenAIAdvisorClient` maps
the same exchange to the OpenAI Responses API with bounded non-streaming
structured output and response storage disabled.
The review-first CLI may instead select the experimental `gigachat` extra;
the reference-agent script itself retains its existing deterministic/OpenAI
choices.

## Tests

`tests/test_domain_agnostic_pipeline.py` covers the main pipeline:

- schema profiling
- relationship inference
- formula inference
- temporal rule inference
- conditional rule inference
- aggregate mapping inference/validation
- deterministic generation
- no copied source rows
- generated dataset validation
- CLI profile/infer/generate/validate flow
- safe profile cache reuse

`tests/test_mcp_generator_transport.py` and
`tests/test_mcp_trino_transport.py` cover ordered audited transport
registration. `tests/test_mcp_generator_server.py`,
`tests/test_mcp_trino_server.py`, `tests/test_safety.py`, and
`tests/test_ai_trino_workflow.py` call application services directly to cover
path isolation, SQL allowlists, inline Trino profile handoff, raw-profile
rejection, non-copy checks, manifests, and the complete profile-to-CSV
workflow.

`tests/test_agent.py` covers the review-first agent workflow and confirms that
planning does not write generated data.

`tests/test_duckdb_profiling.py` and
`tests/test_duckdb_distinct_security.py` cover complete-profile equivalence at
the handoff and the keyed spill, deadline, failure and cleanup boundaries.

`tests/test_privacy_semantic_accuracy.py` evaluates the independently labeled
synthetic corpus in `tests/fixtures/privacy_semantic_accuracy.json`, separating
semantic precision/recall from conservative privacy protection.
