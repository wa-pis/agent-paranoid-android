# Application Boundaries

This page records the current observable surfaces and dependency ownership,
including the additions shipped in `1.6.0rc5`. The original 1.0 boundary
inventory and completed extraction remain the historical baseline; current
contract fixtures include later reviewed additions. This inventory does not
declare internal modules public or approve a contract change.

Stable `1.6.0` retained the accepted RC5 runtime and completed its finite
fictional transformation/session campaign and public verification. See
[stable evidence and coverage limits](../release-evidence-1.6.0.md).
References to the “1.6 RC” composition identify the historical implementation;
later feedback additions remain subject to their own reviewed contracts.
Release acceptance does not authorize a dataset or issue preservation consent.

The golden fixtures under `tests/fixtures/contracts/` remain authoritative.
The original reviewed activation added `transform-execute` and local
`transform-approve` CLI entrances and the workspace consumer
`execute_transformation`. They share fixed-snapshot application enforcement;
MCP has no preservation-receipt issuer. Ordinary generation remains source-free. These
original additions have exact-SHA safety evidence in ActivationSafety-R3; the
contract fixtures include their registration. That historical evidence does
not clear later changes by itself. Published RC5 also registers `transform-batch`,
`common_transformation` and `configured_query_session`; their current composition
is described below and in [MCP usage](../how-to/mcp.md#common-profile-workflow-16-rc).
The [published RC5 evidence](../release-evidence-1.6.0rc5.md) records release
acceptance and its limits. The later stable campaign completed with the
[recorded finite coverage](../release-evidence-1.6.0.md). Registration and
release acceptance remain separate from dataset approval; MCP has no
preservation-receipt issuer.
This page makes their ownership and the current architectural pressure visible
in one place so each extraction can be reviewed against the same baseline.

## Scalable Entity Writer Ownership

`io.scalable` coordinates bounded tasks, creates the invocation budget and owns
bundle metadata, staging identity and atomic publication/rollback. It delegates
one entity's CSV/JSON/Parquet lifetime, batch checks, typed cumulative statistics,
relationship metrics and generating progress to `io.scalable_writer`. The lower
owner receives the original budget and live batch/resource inputs, closes its
iterator and file resources, and has no reverse coordinator, workflow, agent or
transport import. The coordinator retains its internal limited-writer class
alias and live JSON-row-limit override; completed progress remains after
publication. This internal boundary changes no public import, seed stream,
limit or publication contract.

`io.generation_result` owns the metadata-only `DatasetGenerationResult` contract
shared by the workflow and scalable bundle engines. The established
`io.workflows`, `io` and package-root exports refer to that same class, with the
same fields, schema and origin literals. The model owner imports only typed
settings and validation contracts, so constructing a scalable result has no
reverse workflow dependency. Generation, budgets and publication remain with
their existing engine and workflow owners. Explicit compatibility metadata keeps
the historical `test_data_agent.io.workflows` class module reference.

## Capacity Calibration Ownership

`io.capacity` retains public safety/schema admission, pure forecasting, initial
budget findings and the explicit opt-in decision. `io.capacity_calibration`
owns calibration-only admission, numeric-only cache, bounded synthetic child
and sample lifetime, extrapolation and optional cache write. Typed original
inputs and an explicit findings callback preserve original check/recomputation
order. The lower owner has no reverse coordinator, CLI/MCP or agent import; its
worker lazily uses bundle generation for private synthetic samples. The original
`python -m test_data_agent.io.capacity` child entry and same-function worker
alias remain compatible. Public contracts, cache key/shape, policy ceilings,
unknown-duration reasons and cleanup/error behavior remain unchanged.

## Process Entry Points

- `test-data-agent` -> `test_data_agent.cli:main`
- `test-data-agent-mcp-generator` ->
  `test_data_agent.mcp_generator_server:main`
- `test-data-agent-mcp-trino` ->
  `test_data_agent.mcp_trino_server:main`

These entry-point names and targets must continue to resolve throughout the
refactor. A thin compatibility wrapper may retain an old target while the
composition root moves internally.

## JSON Schema Import Ownership (Local, Unreleased)

The local `import-json-schema` command adds a review-only file consumer in this
development checkout and locally built unpublished `1.9.0rc1` artifacts; it is
absent from published stable `1.8.2`.
`cli_parser.py` declares the required options and `cli_commands.py` delegates
to the private `io/_json_schema_import.py:import_json_schema_file` workflow.
That workflow owns bounded single-capture file access, identity/stability checks,
safe failure conversion, the typed `JsonSchemaFileImportResult` summary and
fresh-destination JSON publication through the existing artifact writer. It
retains one original `GenerationBudget` throughout.

The lower private `adapters/_json_schema.py` maps captured bytes with existing
models, field rules and safety checks; `_json_schema_decode.py` owns bounded
strict JSON decoding. These owners have no file publication, CLI/MCP, database,
provider or generation dependency. Core models and shared generation/validation
semantics remain unchanged. No package Python export, source auto-detection or
MCP tool is added. The candidate requires review before separate generation;
saving it does not approve a dataset. See the
[local CLI contract](cli.md#import-json-schema-local-unreleased).

## Public Python Imports

The current 67-name `test_data_agent.__all__` inventory is protected by
`public-python-api.json`. The exports are grouped below only to show
ownership; grouping does not change their compatibility status.

Core data, result, error, and version contracts:

- `DATASET_SPEC_SCHEMA_VERSION`, `DatasetProfile`, `DatasetSpec`,
  `LocalCategoryField`
- `DatasetGenerationResult`, `DatasetValidationReport`
- `CliErrorCode`, `CliErrorDetail`, `CliErrorResponse`, `CliSuccessResponse`
- `DoctorCheck`, `DoctorResponse`, `DoctorStatus`
- `SqlQueryAdapter`, `SqlQueryProfileLimits`, `SqlQueryProfileRequest`
- `__version__`

Agent models and enums:

- `AgentApprovalReceipt`, `AgentCompletionCheckpoint`
- `AgentFieldReference`, `AgentFieldSummary`,
  `AgentGenerationSummary`
- `AgentNextAction`, `AgentPlanSummary`,
  `AgentRecoverySummary`
- `AgentRelationshipSummary`, `AgentRequest`, `AgentResult`
- `AgentReviewEntitySummary`, `AgentReviewFieldSummary`
- `AgentReviewReport`, `AgentReviewSafetySummary`,
  `AgentReviewState`
- `AgentSourceType`, `AgentWorkspaceStatus`

Advisor contracts:

- `AdvisorContractError`, `AdvisorExchange`,
  `AdvisorExchangeClient`
- `AdvisorProposal`, `AdvisorRequest`,
  `AdvisorReviewArtifact`
- `DatasetAdvisor`, `ExchangeDatasetAdvisor`

Public operations:

- `advise_agent_workspace`, `advise_dataset_spec`
- `advisor_proposal_json_schema`, `apply_agent_advisor_proposal`
- `approve_agent_workspace`, `build_agent_advisor_exchange`
- `build_agent_advisor_request`, `build_advisor_exchange`
- `build_advisor_request`, `build_advisor_review_artifact`
- `detect_agent_source_type`, `generate_dataset`
- `generate_dataset_bundle`, `infer_dataset_spec`
- `inspect_agent_workspace`, `plan_agent_profile`
- `plan_agent_request`, `recover_agent_workspace`
- `profile_postgres_query_source`, `profile_trino_query_source`
- `review_agent_workspace`, `solve_constraints`
- `validate_advisor_proposal`, `validate_dataset`

The Python `infer_dataset_spec` planner accepts an optional keyword-only
`budget` for its profile safety scan and its existing conditional safety
check of the resulting specification. Pass the caller's active
`GenerationBudget` to share that deadline. Without a budget, existing
timing behavior remains unchanged. This option does not time the planner's
general traversal.

## CLI Surface

`cli-parser-surface.json` tracks these 32 commands in this local checkout: the 30
commands listed below and local unreleased `import-json-schema` and
`import-postgres-ddl` consumers described in their ownership sections. The published stable `1.8.2` package does not provide that
additional command. The inventory includes transformation entrances added after
the original 1.0 baseline:

- `generate`, `export-postgres-sql`, `profile-example`, `infer-spec`, `discover-relationships`, `profile-csv`, `profile-parquet`,
  `transform-review`, `transform-execute`, `transform-approve`,
  `profile-postgres`, `profile-query`
- `transform-batch` (create, review, approve, validate, execute and configured
  `query-execute`; receipt issuance remains local controlling-TTY only)
- `generate-from-csv`, `validate`, `generate-from-example`, `estimate-capacity`
- `demo`, `doctor`, `audit-verify`, `completion`
- `agent-plan`, `agent-approve`, `agent-recover`
- `agent-advise`, `agent-advisor-request`
- `agent-advisor-apply`, `agent-status`, `agent-review`
- `examples`

Compatibility aliases remain:

- `generate-from-csv-folder` -> `generate-from-example`
- `profile-csv-folder` -> `profile-example`

The parser, option defaults, structured success/errors, doctor states,
parser-derived completion, human output, and exit-code meanings remain owned
by `cli_parser.py`, `cli_contract.py`, and `cli_presenter.py`.
`cli.py:build_parser` separately registers `transform-batch` and its `main`
dispatches that command to `cli_transformation_candidate.py`; the other
handlers are composed by `cli_application.py`. Moving handlers must not change
those contracts.

## MCP Tool Surfaces

`mcp-generator-tools.json` freezes these 16 tools in the running generator
server composition:

- `approve_dataset_plan`, `estimate_dataset_capacity`, `export_dataset`, `generate_dataset`
- `review_transformation` (read-only local snapshot review; no execution or receipt)
- `execute_transformation` (reviewed snapshot/receipt consumer; no receipt issuer)
- `common_transformation` (bounded common-profile review/validate/execute consumer)
- `configured_query_session` (configured capture, frozen review/validate/execute
  and close; no receipt issuer or row-returning response)
- `infer_dataset_spec`, `inspect_dataset_plan`, `plan_dataset`
- `plan_trino_dataset`, `profile_csv`, `profile_parquet`,
  `recover_dataset_plan`, `validate_dataset`

`mcp_generator_server:main` injects the workspace and session manager needed for
the two common/configured consumers. The module-level SDK object retains the
14 base tools and no SQL sessions; it is not the full running-server inventory.

`mcp-trino-tools.json` freezes these default aggregate-only Trino tools:

- `describe_table`, `list_catalogs`, `list_schemas`,
  `list_tables`
- `profile_aggregate_mapping`, `profile_column`
- `profile_conditional_allowed_values`,
  `profile_conditional_required`
- `profile_foreign_key`, `profile_formula_rule`
- `profile_table`, `profile_table_safe`
- `profile_temporal_ordering`

The explicit opt-in row-returning tools are outside that default fixture.
`run_safe_select` is registered only when `TRINO_ENABLE_SAFE_SELECT=true`,
masks every returned string, and does not inherit the default
source-literal-free guarantee for remaining non-string values.

Tool names, descriptions, input/output schemas, ordering, audit wrapping, and
safety behavior remain compatibility-gated. Transport extraction must not move
SQL, path, profile, or generation policy into FastMCP registration.
Sensitive numeric Trino columns expose counts, cardinality, sign presence, and
decimal order of magnitude only. Exact extrema and percentiles are neither
queried nor carried into profiles, specs, or planning artifacts.

## Artifact Contracts

The versioned contract catalog contains:

- `advisor-exchange.json`, `artifact-layout.json`, `boundary-compatibility.json`
- `cli-agent-plan.json`, `cli-parser-surface.json`
- `dataset-spec.json`, `generation-manifest.json`
- `mcp-generate.json`, `mcp-generator-tools.json`
- `mcp-plan.json`, `mcp-trino-tools.json`
- `public-python-api.json`, `validation-report.json`

The review-first agent workspace publishes these stable names:

- `agent_request.json`, `agent_plan.json`, `profile.json`
- `dataset_spec.yaml`, optional `advisor_review.json`
- `approval_receipt.json`, `agent_result.json`
- `generated/`, containing `agent_completion.json`

Generated bundles retain entity data files plus
`generation_manifest.json`, `validation_report.json`, and the
reviewed spec/profile artifacts. Rule-driven generation may add
`business_validation_report.json`. Additive files or fields still require
the existing contract review; rename or removal is breaking.

## Current Dependency Direction

The current dependencies after completed extraction increments are:

| Owner | Current dependencies |
| --- | --- |
| `__init__.py` | agent, advisor, core, CLI contracts, generation, I/O workflows, validation, version |
| `cli.py` | public entry point, parser composition, common-profile registration/dispatch, parser/presenter contracts, and compatibility wrappers |
| `cli_parser.py` | shared dataset/agent/utility command registration, argument validation, errors and completion inventory |
| `cli_application.py` | handler composition and first-owner dispatch for commands other than the directly dispatched common workflow |
| `cli_transformation_candidate.py` | registered local execution/approval and common-profile operation adapters; internal candidate helper names remain non-public |
| `cli_agent.py` | `agent-*` request translation, handler dispatch, lifecycle services, provider adapter, and presenters |
| `cli_commands.py` | dataset and utility handlers, I/O workflows, audit, demo, rules, and presenters |
| `cli_dependencies.py` | optional-extra module catalog, injected availability inspection, and normalized installation errors |
| `cli_doctor.py` | installation diagnostics, synthetic quickstart smoke, and redacted optional-capability smoke orchestration |
| `providers/openai.py`, `providers/gigachat.py` | optional provider-specific structured transports behind the provider-neutral exchange; no application authority |
| `agent.py` | compatibility exports plus deterministic generation and completion validation |
| `agent_contracts.py` | core field, relationship, and settings models only |
| `agent_planning.py` | adapters, contracts, core, generation planning, profiling, safety, and workspace-store port |
| `agent_review.py` | contracts, planning settings validation, bounded artifact readers, profile safety, and injected workspace status |
| `agent_approval.py` | contracts, review context, bounded artifact readers, workspace-store publication, and injected status/generation ports |
| `agent_recovery.py` | contracts, review/approval context, bounded artifact readers, workspace-store publication, and injected completion validation |
| `agent_advising.py` | advisor contracts, review context, bounded artifact readers, atomic spec publication, and injected workspace status |
| `agent_status.py` | contracts, bounded artifact readers, review/recovery inspection, and read-only lifecycle reconstruction |
| `workspace_store.py` | typed workspace paths and transitions, core profile/spec models, bounded artifact I/O |
| `io/path_policy.py` | descriptor-relative no-follow file/folder publication, inode revalidation, and guarded cleanup |
| Generator MCP server | agent, adapters, audit, core, I/O, rules, safety, generator transport factory |
| `mcp_transformation_candidate.py` | registered transformation, common-profile and configured-session adapters, workspace confinement and budget composition; no receipt issuer |
| `io/transformation_batch_workflow.py` | typed common-profile review/validate/execute orchestration and metadata serialization |
| `io/transformation_query_workflow.py` | administrator-configured PostgreSQL/Trino capture into owned frozen snapshots, then common-profile composition without recapture |
| `io/workspace_paths.py` | explicit-root canonical confinement, root validation and shared error type; no environment or transport imports |
| `io/transformation_query_sessions.py` | instance-owned frozen captures, bounded admission/expiry/cleanup, common execution and explicit-root I/O workspace confinement |
| `trino_config.py` | environment parsing, credential-free JDBC-style endpoint normalization, validated catalog/schema defaults, typed exact/table-wildcard column selectors, connection settings, allowlist inputs, and resource budgets |
| `trino_auth.py` | runtime secret references, six authenticated driver methods, fixed authentication diagnostics, and origin/deadline-guarded OAuth HTTP adapter; no CLI/browser ownership |
| `io/commands.py` | source command orchestration, including the explicitly registered local-terminal Trino OAuth browser callback |
| `postgres_config.py` | PostgreSQL source identity, credential-free JDBC-style endpoint normalization, connection settings, typed mandatory exact/table-wildcard column selectors, secret indirection, and profiling budgets |
| `postgres_client.py` | injected-driver PostgreSQL sessions, forced read-only connection settings, cumulative profiling budgets, bounded result fetching, and redacted failures |
| `postgres_query_builders.py` | allowlisted PostgreSQL metadata, aggregate shape, local category candidate, and relationship coverage queries without source-row access |
| `postgres_profiler.py` | bounded wildcard metadata expansion plus complete allowlisted PostgreSQL aggregate normalization into qualified `DatasetProfile` entities and declared relationships |
| `sql_query_source.py` | bounded local query-file loading, strict PostgreSQL/Trino AST policy, source authorization, wildcard expansion, and source-free fingerprinting |
| `sql_query_profiling.py` | adapter-neutral no-row schema and aggregate-only virtual-entity normalization without query-row access |
| `sql_query_adapters.py` | existing PostgreSQL/Trino client/config composition for allowlisted query-source profiling |
| `postgres_sql_export.py` | deterministic validated PostgreSQL DDL/INSERT rendering and atomic one-file publication without source access |
| `trino_sql_policy.py` | identifier validation, allowlists, SQL parsing, and bounded read-only policy |
| `trino_query_builders.py` | typed, parameterized metadata and aggregate profiling query construction without I/O |
| `trino_client.py` | injected driver access, per-client runtime authentication reuse, verified authenticated connections, session resource budgets, result limits, row conversion, and cleanup |
| `trino_profiling.py` | allowlisted metadata, deterministic wildcard expansion/preflight, and aggregate-only profiling orchestration with injected query fetching |
| `trino_masking.py` | sensitive-value masking, synthetic category summaries, safe column completion, and opt-in safe-select masking |
| Trino MCP server | audit, extracted Trino config/policy/query builders/client/profiling/masking, compatibility wrappers, Trino transport factory |
| MCP transport modules | optional FastMCP and audit wrapping around supplied callables; detached typed budget-error translation, not limit enforcement |
| generation/profiling/validation/rules | core models and pure policy helpers |

Exact local category values pass the shared `core.privacy` content validator
before retention. The validator rejects sensitive fields, identifiers,
quasi-identifiers, unsupported scalars, sensitive-looking values, free text,
excess cardinality, and overlong values without echoing source content.

The two server modules currently import their transport factory to assemble the
executable server. `agent.py` and `cli.py` remain compatibility owners around
their extracted services; `mcp_trino_server.py` retains the responsibilities
recorded in the archived boundary plan. These boundaries are not permission to
reverse safety dependencies during extraction.

`io/workspace_paths.py` owns canonical workspace resolution and `WorkspacePathError`.
The server retains compatible helpers and operator configuration selection;
configured query sessions receive that trusted confinement root separately from
the requested session root. Construction no longer imports the server resolver.
Descriptor-based publication, path identity and lifecycle controls remain in
existing owners. Configured sessions now receive a typed per-operation budget factory from
composition and no longer import MCP adapters. This is a scoped session
boundary improvement, not a package-wide transport-independence claim. The architecture gate checks
the shared policy owner and forbids the session resolver reverse import; its cycle
check still covers named modules rather than every transformation/session import.

The target direction remains:

```text
CLI/MCP composition -> application services -> policy/core -> typed ports
                                              -> filesystem/database adapters
```

Safety policy must be callable below transports. Core and application services
must not import CLI presentation or FastMCP registration. Compatibility modules
may import extracted implementations temporarily, but extracted services must
not import those wrappers back.

## Migration Notes

No user migration is required for these internal ownership changes. Public
package imports, CLI commands, MCP tools, error behavior, and artifact formats
remain available through their existing entry points.

| Previous owner | Canonical internal owners | Retained compatibility entry point |
|---|---|---|
| `agent.py` lifecycle and workspace persistence | `agent_contracts.py`, `agent_planning.py`, `agent_review.py`, `agent_approval.py`, `agent_recovery.py`, `agent_advising.py`, `agent_status.py`, and `workspace_store.py` | `agent.py` and package-root exports |
| `cli.py` composition and command handlers | `cli_application.py`, `cli_agent.py`, `cli_commands.py`, `cli_dependencies.py`, and `cli_doctor.py` | `cli.py` and the installed CLI |
| `mcp_trino_server.py` configuration, SQL policy, query construction, client access, profiling, and masking | `trino_config.py`, `trino_sql_policy.py`, `trino_query_builders.py`, `trino_client.py`, `trino_profiling.py`, and `trino_masking.py` | `mcp_trino_server.py` and its MCP tool surface |

External callers should continue using the documented package, CLI, and MCP
entry points. Internal contributors may import the canonical owners directly.
Compatibility wrappers remain in place for the normal compatibility window;
their eventual removal would require a separately documented public migration.

### Workspace Store Migration

`workspace_store.py` now owns workspace artifact paths, typed persistence ports,
atomic plan publication, and completion-marker publication. `agent.py` remains
the compatibility owner for its existing constants, `AgentArtifacts`, and
`agent_artifacts` import paths while lifecycle services are extracted.

Planning writes into a sibling staging directory and renames the complete
workspace into place only after every artifact is ready. A failed plan restores
an existing empty workspace and removes staging data. Completion publishes the
approval receipt before the atomic `agent_result.json` state marker, preserving
the existing checkpoint-based recovery behavior.

### Planning Service Migration

`agent_contracts.py` now owns lifecycle models and `agent_planning.py` owns safe
profile-to-plan orchestration. Public package and `agent.py` imports remain
compatible, and `workspace_store.py` re-exports `AgentArtifacts`. Direct service
calls enforce source-path and profile-safety checks before publishing artifacts.

`agent_review.py` now owns metadata-only review report construction and review
fingerprint refresh. The compatibility wrapper injects `inspect_agent_workspace`;
the extracted service has no reverse dependency on `agent.py`, CLI, or MCP
transports and rejects a replaced spec symlink before reading it.

`agent_approval.py` now owns the reviewed-fingerprint gate, idempotent completed
result handling, and atomic receipt/result publication. Its typed ports inject
workspace inspection and deterministic generation without a reverse dependency
on `agent.py`, CLI, or MCP transports.

`agent_recovery.py` now owns recovery fingerprint checks, interrupted bundle
publication, and recovery-state inspection. Its typed validation port preserves
tamper detection without importing `agent.py`, CLI, or MCP transports.

`agent_advising.py` now owns safe advisor requests/exchanges, persisted proposal
resume, and fingerprint-bound spec application. It remains metadata-only and
injects workspace inspection without importing `agent.py`, CLI, or MCP
transports.

### CLI Doctor Service Migration

`cli_doctor.py` owns installation diagnostics and local capability smoke
orchestration. `cli.py` retains compatibility wrappers and injects its current
module importer and smoke callables. `DoctorReport` separates human text from
typed JSON states and never interprets an import or local smoke as proof of
remote configuration or reachability.

`cli_dependencies.py` centralizes optional-extra discovery and installation
errors for doctor capability checks and provider advice. Importers and loaders
remain injectable so direct service calls preserve fail-closed behavior.

`cli_agent.py` now owns review-first `agent-*` request translation and command
handling. `cli.py` keeps the public entry point and compatibility helpers, then
injects those helpers into the extracted handler without changing parser or
presenter contracts.

`cli_commands.py` now owns dataset and utility command handling, including the
direct business-rule bridge. `cli.py` keeps the existing business-rule
compatibility helper while injecting doctor and rule dependencies.

`cli_application.py` now composes the utility, dataset, and agent handlers and
dispatches to the first handler that owns a command. `cli.py` retains the public
entry point and a thin `run_command` compatibility wrapper with its existing
test override points.

### MCP Transport Budget Factory

Both MCP servers retain their private transport-factory import names as aliases
of one factory in `trino_work_budget`. Each call creates a fresh invocation
budget, charges the complete raw transport payload once, then returns that
budget. The keyword-only limits and their default object remain unchanged.
The aliases retain their server call sites for replacement by application tests;
private callable origin metadata now identifies the shared budget owner.
Request-context lookup remains local to each server and no MCP or SDK dependency
is added to the lower budget owner.

### Trino Configuration Migration

`trino_config.py` now owns validated connection settings, allowlist inputs, and
query resource budgets. `mcp_trino_server.py` re-exports the existing config
types, constants, and parsing helpers for compatibility while consuming the
extracted configuration without adding a Trino-client or MCP dependency to that
boundary.

### Trino SQL Policy Migration

`trino_sql_policy.py` now owns identifier validation, allowlist enforcement,
and bounded read-only SQL validation. `mcp_trino_server.py` re-exports the
existing policy errors, constants, and helpers while using the extracted policy
before any client execution.

### Trino Query Builder Migration

`trino_query_builders.py` now owns metadata, aggregate profiling, and rule
profiling query construction as typed `TrinoQuery` values.
The builders validate identifiers, keep source values in bound parameters, and
perform no I/O. `mcp_trino_server.py` retains orchestration and compatibility
exports while passing built queries to the existing bounded client path.

### Trino Client Migration

`trino_client.py` now owns configured driver connections, fail-closed session
resource budgets, a process-wide concurrency cap, client-side result limits,
row conversion, and nested cursor/connection cleanup. `mcp_trino_server.py` retains its existing
`_execute_query`, `_fetch_dicts`, `trino`, and error imports as compatibility
wrappers while delegating execution to the injected `TrinoClient` boundary.

### Trino Profiling Migration

`trino_profiling.py` now owns allowlisted metadata inspection, aggregate-only
table and column profiling, and count-only rule profiling behind an injected
`TrinoQuery` fetcher. Direct service calls enforce the explicit configuration
allowlist before I/O, and condition values remain bound parameters rather than
SQL or result metadata. `mcp_trino_server.py` keeps the existing public tool
functions as wrappers and injects the safe column summarizer from
`trino_masking.py`.

### Trino Masking Migration

`trino_masking.py` now owns content-aware value masking, masked sensitive
patterns, synthetic category-rank summaries, safe column-profile completion,
and opt-in safe-select result masking. Aggregate profiles replace source
categories with synthetic labels or masked patterns. Safe-select recursively
masks every returned string, including binary source representations, and masks
non-string fields or values recognized as sensitive. Allowed non-string source
values may remain when the detector does not classify them as sensitive, so the
returned rows are outside the source-literal-free guarantee
for the default aggregate-only tools. `mcp_trino_server.py` retains the
remaining tool functions and privacy helper imports as compatibility exports
while delegating masking below the transport boundary.

### Trino MCP Privacy Boundary

The former row-sampling diagnostic is no longer registered or retained as a
public Python compatibility wrapper, masking-service method, or query builder.
The default aggregate-only tools provide metadata and profiling. The explicit
opt-in row-returning tools include `run_safe_select`, which masks every string
recursively inside bounded composite values but is not a source-literal-free
replacement for that diagnostic.

### Architecture Gate

`tests/test_application_architecture.py` parses package imports and definitions
without importing optional transports. It rejects CLI/MCP dependencies from
lower-layer agent and Trino services, domain ownership inside MCP registration,
missing direct policy dependencies, duplicate safety-policy definitions, and
cycles across the extracted boundary modules.

## Per-Increment Review

Each refactor pull request must:

1. name the responsibility being moved and the old compatibility owner;
2. preserve the golden fixtures listed above without regeneration;
3. add direct-service tests for the moved safety boundary;
4. add or tighten an architecture dependency rule when a new boundary exists;
5. run the focused tests plus the relevant public contract gates.

See [Public Stability](stability.md) for change classification and the
[archived OpenSpec](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/archive/2026-08-01-application-boundaries-refactor/proposal.md)
for the completed 1.0 staged extraction plan. Later additions remain subject to
their own reviewed contracts and gates.

### 1.6 RC Composition

The 1.6 RC composition adds `transform-batch`, including `query-execute`,
and the running generator MCP server adds `common_transformation` and
`configured_query_session`. Their operations share application enforcement;
only local controlling-TTY approval issues a preservation receipt.
`io/transformation_query_sessions.py` owns bounded frozen captures across MCP
requests, expiry and shutdown cleanup; `mcp_generator_server:main` injects and
closes that owner. The default module-level SDK object owns no SQL sessions.
RC5 publication is recorded separately from this ownership map. Registration
is not dataset authorization or completion of the broader transformation/session
acceptance campaign.

<a id="capacity-and-scalable-generation-unreleased"></a>

## Capacity And Scalable Generation

Stable `1.8.2` already provides the workspace-scoped generator MCP tool
`estimate_dataset_capacity` and the capacity/scalable generation owners below.
The unpublished `1.9.0rc1` refinements retain these public execution boundaries;
their final acceptance is tracked in the [candidate status](../1.9.0rc1-release-status.md).
The CLI `estimate-capacity` and Python `io.capacity.estimate_dataset_capacity`
share the pure `generation.capacity` forecast and bounded synthetic calibration.
`core.execution_policy` owns the finite opt-in policy; `generation.scalable` owns
deterministic row tasks. `io.scalable` owns bounded processes, streaming writers,
progress and atomic publication; `io.scalable_validation` rechecks generated
bundles without reusing database/source read budgets. Agent lifecycle services
retain exact-fingerprint human approval and recovery authority. Legacy generation
and its seeded output remain the default. See [capacity usage](../how-to/dataset-capacity.md).

## PostgreSQL DDL Import Ownership (Local, Unreleased)

This owner is available in the development checkout and locally built unpublished
`1.9.0rc1` artifacts; published stable `1.8.2` does not include the command.

`import-postgres-ddl` delegates from CLI parsing/dispatch to the private
`io/_postgres_ddl_import.py` workflow. Stable bounded capture reuses the existing
metadata importer capture owner; candidate publication uses the existing
atomic no-overwrite spec writer. One original budget spans those operations.
The pure `adapters/_postgres_ddl_parse.py` grammar and `_postgres_ddl.py` mapper
have no database, SQL execution, file publication, provider or generation
capability. Existing typed models, rules and safety retain policy ownership.
The command saves an unapproved recipe only; unsupported constraints fail
explicitly. It adds no package-root Python export or MCP/transform registration.
See the [local contract](cli.md#import-postgres-ddl-local-unreleased).
