# Agent Orchestration Specification

## Purpose

Provide a safe AI-agent-ready orchestration layer that plans synthetic data
generation, requires review before generation, and delegates all deterministic
work to existing profile, spec, generation, validation, and safety code.

## Requirements

### Requirement: Agent Planning Stops Before Generation

The agent orchestration layer SHALL create review artifacts and stop before
writing generated datasets unless an explicit approval step is invoked.

#### Scenario: CSV folder is planned

- **GIVEN** a folder of source CSV files
- **WHEN** `agent-plan` runs
- **THEN** it writes `profile.json`, `dataset_spec.yaml`, `agent_request.json`,
  and `agent_plan.json`
- **AND** it does not write a `generated/` dataset folder

### Requirement: Approval Uses Reviewed DatasetSpec

The approval step SHALL load the prepared workspace and generate from the
reviewed `dataset_spec.yaml`.

#### Scenario: Workspace is approved

- **GIVEN** an agent workspace created by `agent-plan`
- **WHEN** `agent-approve` runs
- **THEN** generation uses the workspace `dataset_spec.yaml`
- **AND** generated artifacts are written under `generated/`
- **AND** `validation_report.json` and `generation_manifest.json` are written

### Requirement: Agent Does Not Return Rows

Agent orchestration SHALL return summaries and artifact paths instead of raw
source rows or generated rows.

#### Scenario: Agent plan or approval completes

- **GIVEN** an agent operation succeeds
- **WHEN** the CLI or API returns a result
- **THEN** the result contains phase, steps, artifact paths, counts, seed, and
  validation status
- **AND** it does not include dataset rows

### Requirement: Source Reuse Checks Remain Deterministic

Approved generation SHALL reuse the existing deterministic source-row safety
checks when source CSV data is available.

#### Scenario: CSV source is approved

- **GIVEN** the agent source is a CSV file or CSV folder
- **WHEN** generated rows are produced
- **THEN** source-row reuse checks run before output is committed
- **AND** the manifest reports `source_rows_copied: false`

### Requirement: LLM Is Planner Only

An LLM client SHALL be treated as a planner and reviewer, not as the generator
or validator.

#### Scenario: LLM client orchestrates the workflow

- **GIVEN** an LLM client is connected to the project
- **WHEN** it needs synthetic data
- **THEN** it may call `agent-plan`, summarize the `DatasetSpec`, request
  approval, and call `agent-approve`
- **AND** deterministic Python code performs generation and validation

### Requirement: Advisor Integration Is Provider Neutral

The agent workflow SHALL expose a typed provider-neutral interface that accepts
safe profile metadata and proposes a structured `DatasetSpec`.

#### Scenario: A model adapter proposes a DatasetSpec

- **GIVEN** a profile that passes the existing profile safety checks
- **WHEN** a provider adapter receives an advisor request
- **THEN** the request contains safe metadata, a deterministic baseline spec,
  and their SHA-256 fingerprints
- **AND** profile text is marked as untrusted data
- **AND** the request contains no source rows, generated rows, credentials, or
  provider SDK objects

### Requirement: Advisor Output Is Untrusted And Review Only

Model-produced proposals SHALL be validated before they can enter the reviewed
generation workflow.

#### Scenario: A structured proposal is returned

- **GIVEN** a proposal bound to the request fingerprints
- **WHEN** the core validates it
- **THEN** Pydantic validates the full `DatasetSpec`
- **AND** schema identity and core-owned safety settings remain unchanged
- **AND** sensitive and identifier classifications cannot be weakened
- **AND** the result requires human approval and performs no generation

### Requirement: Advisor Proposals Enter The Existing Review Gate

The agent workflow SHALL persist validated advisor proposals as review
artifacts and SHALL require the normal reviewed-spec approval before
generation.

#### Scenario: A pending workspace receives a valid proposal

- **GIVEN** an awaiting-approval agent workspace
- **WHEN** advisor handoff succeeds
- **THEN** `advisor_review.json` binds the safe request, proposal, and proposed
  spec fingerprint
- **AND** `dataset_spec.yaml` is updated atomically
- **AND** pending status summarizes the current effective spec
- **AND** interruption can resume without another provider call
- **AND** conflicting human edits fail closed

### Requirement: Advisor Exchange Has A Provider-Neutral JSON Boundary

The agent workflow SHALL export a safe advisor request and apply an untrusted
structured proposal without requiring a model-provider SDK.

#### Scenario: An external AI client proposes a DatasetSpec

- **GIVEN** an awaiting-approval workspace without an existing advisor review
- **WHEN** the client exports a request and applies a fingerprint-bound
  proposal JSON
- **THEN** request output contains safe metadata and no rows or credentials
- **AND** proposal input is bounded and validated by the existing advisor
  contract
- **AND** persistence is retryable and rejects stale or conflicting content
- **AND** generation still requires explicit reviewed-spec approval

### Requirement: Advisor Exchange Is Self Describing

The agent workflow SHALL provide a versioned provider-neutral exchange that
separates trusted instructions, untrusted request data, and the structured
response schema.

#### Scenario: An external AI client exports an exchange

- **GIVEN** a valid awaiting-approval workspace
- **WHEN** exchange-mode advisor export runs
- **THEN** package-owned trusted instructions are separate from the request
- **AND** the request remains fingerprint-bound and explicitly untrusted
- **AND** the response JSON Schema is generated from `AdvisorProposal`
- **AND** modified instructions or schema fail validation
- **AND** export has no provider, persistence, approval, or generation side
  effect

### Requirement: Advisor Client Adapter Preserves Trust Boundaries

The agent workflow SHALL adapt application-owned structured-output clients
without giving them authority over validation, approval, or generation.

#### Scenario: An in-process provider client returns a proposal

- **GIVEN** a safe fingerprint-bound advisor request
- **WHEN** `ExchangeDatasetAdvisor` invokes a structured-output client
- **THEN** the client receives a defensive copy of the self-describing exchange
- **AND** trusted instructions remain separate from untrusted request metadata
- **AND** the response is validated against the original request
- **AND** client mutation cannot weaken the validation source
- **AND** no persistence, approval, or generation occurs

### Requirement: Reference Agent Flow Is Runnable And Review Gated

The project SHALL provide an executable application-layer example covering the
complete advisor-assisted workflow without requiring a provider SDK.

#### Scenario: A user runs the reference flow

- **GIVEN** a supported source and a new workspace
- **WHEN** reference planning and advisor proposal complete
- **THEN** safe review artifacts are written and generation does not start
- **AND** status reports the exact current spec fingerprint
- **AND** approval requires that human-reviewed fingerprint
- **AND** a mismatch fails before generated output exists
- **AND** successful approval generates, validates, and reports metadata
  without returning rows

### Requirement: Provider Example Is Optional And Review Gated

The project SHALL provide an optional real-provider advisor example without
adding that provider SDK to the base installation or bypassing core safety
validation.

#### Scenario: OpenAI proposes a DatasetSpec

- **GIVEN** the OpenAI extra, a configured API credential, and a planned agent
  workspace
- **WHEN** the reference agent requests an OpenAI proposal
- **THEN** package-owned instructions and untrusted profile metadata use
  separate request roles
- **AND** the API request disables response storage and requires a structured
  `AdvisorProposal`
- **AND** incomplete, missing, oversized, or invalid responses fail before
  persistence or generation
- **AND** successful output still requires exact-fingerprint human approval
- **AND** the model receives no source rows, generated rows, or database
  credentials

#### Scenario: Base package is installed

- **GIVEN** an installation without the OpenAI extra
- **WHEN** the base package or deterministic reference advisor is used
- **THEN** the OpenAI SDK is not required or imported

### Requirement: Agent Workspace Status Is Observable

The agent workflow SHALL expose read-only status for planned and completed
workspaces without returning dataset rows.

#### Scenario: Workspace status is inspected

- **GIVEN** a valid planned or completed agent workspace
- **WHEN** `agent-status` runs
- **THEN** it reports the phase, next action, artifact paths, and safe summary
- **AND** `--json` returns a versioned typed contract
- **AND** status inspection does not generate data or modify the workspace

### Requirement: Agent Plan Has A Safe Review Summary

The agent workflow SHALL provide a concise metadata-only review summary after
planning and while approval is pending.

#### Scenario: Plan summary is rendered

- **GIVEN** an inferred agent plan
- **WHEN** the CLI or typed API returns its summary
- **THEN** it reports fields, sensitive classifications, relationships,
  confidence, assumptions, and safety warnings
- **AND** untrusted names are escaped for terminal output
- **AND** source values and dataset rows are excluded

### Requirement: Agent Review Has A Detailed Metadata Checklist

The agent workflow SHALL expose a read-only detailed review report for the
current effective `DatasetSpec` before approval.

#### Scenario: A pending workspace is reviewed

- **GIVEN** a valid awaiting-approval workspace
- **WHEN** `agent-review` runs
- **THEN** it reports entity row counts, primary keys, field types,
  nullability, sensitive and identifier flags, semantic types, and
  distribution kinds
- **AND** it reports relationships, privacy defaults, assumptions, warnings,
  planned/current fingerprints, and whether the spec changed
- **AND** distribution values, source values, and dataset rows are excluded
- **AND** human output is bounded and escapes untrusted names
- **AND** JSON output is versioned and reports that generation was not
  performed
- **AND** the workspace is not modified

### Requirement: Agent CLI Has A Versioned Machine Contract

Agent planning, pending/completed status, and approval SHALL support stable
versioned JSON output for automation and AI clients.

#### Scenario: Agent command uses JSON mode

- **GIVEN** an agent CLI invocation with `--json`
- **WHEN** the command succeeds or encounters a known input error
- **THEN** stdout contains one typed versioned result or error
- **AND** stderr is empty
- **AND** errors include stable codes and documented exit status
- **AND** results and errors exclude dataset rows, raw values, and tracebacks

### Requirement: Approval Is Bound To The Reviewed DatasetSpec

Every new agent plan SHALL identify and fingerprint its safe review artifacts,
and approval SHALL require the exact fingerprint of the reviewed effective
`DatasetSpec`.

#### Scenario: Exact reviewed spec is approved

- **GIVEN** a valid agent plan and the fingerprint reported after review
- **WHEN** approval receives that fingerprint
- **THEN** the stored profile and current effective spec are verified before
  generation
- **AND** a typed approval receipt binds the plan identifier, profile
  fingerprint, and reviewed spec fingerprint
- **AND** a mismatch or legacy plan fails before generated output is written

### Requirement: Agent Completion Is Recoverable And Idempotent

The agent workflow SHALL expose interrupted completion as an explicit state and
recover it without regenerating or trusting unverified rows.

#### Scenario: Interrupted completion is inspected and recovered

- **GIVEN** an atomically published generated bundle with its completion
  checkpoint but incomplete root result metadata
- **WHEN** status is inspected and recovery is requested with the reviewed
  fingerprint
- **THEN** status reports `recovery_required`
- **AND** recovery revalidates fingerprints, artifacts, rows, validation, and
  source-row non-reuse before publishing completion metadata
- **AND** repeated approval of a completed matching plan returns its existing
  result without rewriting generated rows

### Requirement: CLI Boundaries Preserve Public Contracts

The CLI SHALL separate interface parsing and presentation from application
dispatch without changing its public contract.

#### Scenario: A CLI boundary is refactored

- **GIVEN** the supported command surface and golden contract fixtures
- **WHEN** parser, dispatch, or presentation code moves behind an internal
  boundary
- **THEN** command names, options, aliases, defaults, help, and exit codes
  remain compatible
- **AND** versioned JSON results and errors retain their schemas
- **AND** human and JSON output remains bounded and contains no dataset rows
- **AND** `test_data_agent.cli:main` remains the package entry point

### Requirement: Agent Input Detection Is Narrow And Validated

The CLI SHALL infer supported agent source types when the input shape is
unambiguous and SHALL retain an explicit override.

#### Scenario: CSV folder is planned without an override

- **GIVEN** a directory containing regular CSV files
- **WHEN** `agent-plan` runs without `--source-type`
- **THEN** it treats the source as a CSV folder
- **AND** normal profiling and safety checks still apply

#### Scenario: JSON input is detected

- **GIVEN** a JSON input
- **WHEN** source detection runs
- **THEN** the bounded profile/spec loader validates its content
- **AND** only safe profile metadata is accepted by `agent-plan`

#### Scenario: Detection is ambiguous or unsupported

- **GIVEN** an empty folder, unsupported file, or DatasetSpec
- **WHEN** source detection runs
- **THEN** it fails with an actionable command or override

### Requirement: External Advisor Application Is Retryable And Fail Closed

External proposal application SHALL resume the same validated exchange after
interruption and SHALL reject stale, different, or conflicting content.

#### Scenario: Proposal application is retried

- **GIVEN** a persisted review artifact and an unchanged baseline spec
- **WHEN** the same proposal is applied again
- **THEN** the proposed spec is applied without another provider call

#### Scenario: Proposal or workspace no longer matches

- **GIVEN** stale fingerprints, different proposal content, a conflicting
  spec edit, malformed input, a link, or an oversized file
- **WHEN** proposal application is attempted
- **THEN** it fails before generation or approval

### Requirement: Advisor Handoff Is Recoverable And Conflict Safe

Advisor persistence SHALL recover from interruption without recalling the
provider or overwriting a conflicting human edit.

#### Scenario: Persistence stops after the review artifact

- **GIVEN** a valid `advisor_review.json` and the unchanged baseline spec
- **WHEN** advisor handoff is retried
- **THEN** the persisted proposal is revalidated and applied
- **AND** the provider is not called again

#### Scenario: The spec changes after advisor review

- **GIVEN** a persisted advisor review
- **WHEN** `dataset_spec.yaml` matches neither its baseline nor its proposed
  fingerprint
- **THEN** handoff fails without modifying the spec

### Requirement: Advisor Metadata Is Treated As Untrusted Data

Profile names, descriptions, and safe distribution values SHALL be marked and
handled as untrusted data rather than model instructions.

#### Scenario: Profile metadata contains instruction-like text

- **GIVEN** an entity or field name containing instruction-like text
- **WHEN** an advisor request is built
- **THEN** the text remains structured metadata
- **AND** the request policy tells provider adapters to treat profile text as
  data

### Requirement: Relationship Discovery Is Reviewable And Deterministic

AI-assisted relationship and business-rule discovery SHALL use bounded safe
metadata and SHALL require deterministic validation and human review before a
proposal affects generation.

#### Scenario: A likely relationship is discovered

- **GIVEN** bounded profiles contain compatible types, cardinality, null and
  distinct ratios, temporal compatibility, and safe relationship evidence
- **WHEN** deterministic mining and an advisor produce a candidate
- **THEN** the proposal records fields, relationship type, confidence,
  evidence, assumptions, and review status
- **AND** it contains no raw source rows or sensitive raw values

#### Scenario: An advisor proposes an unsupported relationship

- **GIVEN** a proposal has low confidence, incompatible types, or contradicts
  deterministic evidence
- **WHEN** the proposal is normalized
- **THEN** it remains rejected or requires explicit human review
- **AND** it cannot silently become a generation constraint

### Requirement: Reviewed source and completion integrity

CSV planning SHALL fingerprint the bytes consumed by profiling. The row-reuse
check SHALL compare the bytes it consumes to the reviewed digest.

#### Scenario: Source changes during profiling

- **WHEN** bytes consumed during profiling differ from the source at plan publication
- **THEN** the system SHALL reject the plan before publication

#### Scenario: Completion recovery

- **WHEN** a user recovers an interrupted generated bundle
- **THEN** recovery SHALL verify its checkpoint-bound manifest and complete artifact inventory
- **AND** recovery SHALL reject modified bundles and checkpoints without manifest binding

### Requirement: Configurable deterministic inference

Inference SHALL support a validated, versioned declarative configuration for
extending built-in heuristics with user rules and supported settings. The same
metadata and effective configuration SHALL produce equivalent proposals across
supported source adapters and Python, CLI and MCP, independently of export format.

#### Scenario: Domain-specific identifier rule

- **GIVEN** equivalent safe profiles and a rule matching a domain identifier name
- **WHEN** inference runs through different supported interfaces
- **THEN** it proposes the same typed field interpretation with rule provenance
- **AND** absent configuration preserves existing inference behavior
- **AND** missing metadata is reported rather than invented

### Requirement: Reviewable precedence and configuration identity

Explicit reviewed specification choices SHALL remain authoritative. User rules
SHALL precede built-in heuristic defaults; incompatible equal-priority proposals
SHALL require a diagnostic and review. Effective configuration SHALL be included
in inference evidence and cache/review identity without exposing sensitive values.

#### Scenario: Conflicting custom rules

- **GIVEN** two equal-priority rules propose incompatible field interpretations
- **WHEN** inference evaluates them
- **THEN** it reports the conflict without silently selecting a winner
- **AND** changing configuration invalidates stale inference and approval bindings

### Requirement: Custom heuristics preserve enforcement boundaries

Custom heuristics SHALL remain bounded inference proposals, subject to existing
deterministic validation, privacy, access, resource and approval controls. They
SHALL NOT execute arbitrary code or SQL, copy source rows, grant preservation
authority or replace generation business-rule enforcement.

#### Scenario: Unsafe or invalid customization

- **GIVEN** configuration requests unsupported executable behavior or exceeds limits
- **WHEN** configuration is loaded
- **THEN** it is rejected before inference with a redacted diagnostic
- **AND** no access, preservation or approval authority is granted

#### Scenario: Valid configuration using escaped selectors

- **GIVEN** a valid version 1 configuration with maximum-length Unicode selectors
- **WHEN** the configuration is supplied inline or in a normally encoded CLI options file
- **THEN** the CLI file limit SHALL accommodate that encoding under default input limits
- **AND** inference SHALL produce equivalent evidence across Python, CLI and MCP


### Requirement: Explicit workspace confinement below MCP composition

The internal configured-session workspace resolver SHALL use shared I/O policy
with an explicitly supplied operator-selected confinement root, independently
from the requested session root. MCP composition SHALL retain root-selection and
compatibility wrappers without granting callers a new root-authority field.
Existing workspace refusal, publication identity, no-overwrite, session expiry,
receipt and capture-once controls SHALL remain enforced.

#### Scenario: Requested session root is outside operator confinement

- **GIVEN** a trusted configured workspace and a requested session root outside it
- **WHEN** a configured session owner is constructed
- **THEN** construction rejects before capture or session admission
- **AND** the requested root cannot authorize itself by being reused as confinement

#### Scenario: Existing supported helper and lifecycle behavior

- **GIVEN** fictional workspace inputs and existing server helper callers
- **WHEN** shared path policy replaces the composition-owned implementation
- **THEN** wrapper signatures, error identity and configured root behavior remain compatible
- **AND** publication and session-lifecycle safety checks continue at their existing layers
- **AND** no new MCP tool, approval issuer or transformation extension is activated


#### Scenario: Selected canonical root is replaced before resolution

- **GIVEN** composition has selected a canonical trusted root
- **WHEN** that path is replaced with a symlink outside the selected root
- **THEN** resolution rejects rather than retargeting confinement to the link target
- **AND** session construction performs no capture or publication


### Requirement: Explicit per-request session budget factory

Configured SQL sessions SHALL receive an explicit typed context-manager factory from trusted composition. Each open or consume work operation SHALL obtain a fresh budget capturing its current request and preserving generation, invocation and remaining session deadlines. Close SHALL NOT create a work budget. This SHALL NOT grant caller authority or change receipt, capture or publication controls.

#### Scenario: Requests change between session operations

- **GIVEN** a frozen session opened under one request
- **WHEN** another request consumes it
- **THEN** a fresh budget captures the consuming request
- **AND** no cached opening request or renewed session lifetime replaces its deadline
