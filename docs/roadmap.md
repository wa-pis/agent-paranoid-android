# Roadmap

English · [Русский](ru/roadmap.md)

These are directions, not committed dates. Stable [1.8.2](1.8.2-release-status.md)
is published with publicly verified artifacts; its first documentation checkpoint
[C1 (`e6269d2`)](release-evidence-1.8.2.md#first-accepted-documentation-checkpoint-c1)
passed separate publication and acceptance. Later revisions require their own
checks. [1.8.2rc2](1.8.2rc2-release-status.md) remains published with
publicly verified artifacts, packaging merged fixes, refactoring and the
fictional banking example. Its [evidence](release-evidence-1.8.2rc2.md) separates
source/artifact acceptance from post-publication documentation verification.
Released capabilities include bounded parallel/streaming generation, capacity
forecasts, CPython 3.11–3.15, MCP, configurable inference and shared profiling
privacy. See the [release history](history.md) and supported scope before
planning new features.

## Active priorities — 2027-01-02

The owner changes the focus to product stabilization, accepted-RC3 stable
preparation and practical usefulness. This section supersedes the older planning
windows below; their measurements and delivery history remain retained.
See the [management report](development/product-stabilization-2027.md) for all
open PR decisions, six fictional rehearsals, competitor evidence, pilot kit,
process proposals and owner decisions.

- Prepare [stable 1.9.0](development/stable-release-1.9.0-plan.md) from publicly
  verified [RC3](1.9.0rc3-release-status.md), with only permitted release changes.
  New refactoring/dependencies/features and product documentation improvements
  stay separate. Preparation and a release PR are authorized; publication is not.
- Pause automatic metric-only refactoring. LOC, Radon CC and F/E counts are
  advisory; unmet historical goals remain unmet. Targeted work needs a confirmed
  defect, security risk, measured bottleneck, substantial maintenance cost,
  agreed feature or demonstrated architectural obstacle. Retain all CI, security,
  independent monitoring and release gates.
- Triage the existing queue by practical benefit and total maintenance cost;
  do not merge #866 or other refactors merely because work was invested.
  Preserve reviewed heads and historical evidence. Recommend closures separately
  from executing them under owner authority.
- Verify onboarding on fictional inputs and fix observed EN/RU instruction
  gaps separately. Automated operator rehearsals do not establish human
  usability, demand or participant-pilot success.
- Prepare 3–5 external pilots for backend, ETL, analytics/BI, database testing
  and MCP. Contact participants only after owner permission; record failed
  attempts, help, time to useful valid output and reuse after 30 days.

### Priority and effort guide

| Priority | Admission and intended outcome |
| --- | --- |
| P0 | Reproduced blocking defect or security risk; fix and independently verify the supported route. |
| P1 | Confirmed user obstacle; initially the observed onboarding/effective-spec documentation gaps. |
| P2 | Requested functionality supported by pilot evidence, with audience, support cost, safety, alternative and measurable acceptance. |
| P3 | Technical debt with measured maintenance/performance effect; metrics alone do not admit work. |
| P4 | Bounded research with an explicit product question and stop condition. |

Planning attention: 35% pilots/feedback, 25% useful functionality, 20% reliability
and safety, 10% measured performance, 10% justified refactoring. These are guides,
not quotas or release gates. Product targets are a simple demo within 3 minutes
and a useful valid dataset within 15 minutes; automated runtime and real-user
time, installation/network and documentation-reading time are reported separately.

### Proposed 1.10.0 — owner decision required before implementation

Start with confirmed onboarding and diagnostic problems, then only small
existing-DatasetSpec recipes or improvements with demonstrated demand. Each
proposal must name the problem, demand evidence (including absent evidence),
audience, development/maintenance cost, safety impact, no-feature alternative
and success metric. The report contains the candidate-by-candidate assessment.
No Web UI, REST API, distributed generation, new integration or Plugin SDK is
automatically included. Do not start 1.10.0 implementation before the separate
product-plan decision. Keep source-free generation, read-only allowlisted SQL,
finite budgets, deterministic seed scope and local transformation approval.

## Historical planning checkpoints — retained, superseded as current priorities

The following dated plans and results preserve their original scope. Their old
next-task instructions and provisional windows are historical, not permission
to resume metric-only work or add unaccepted changes to stable.

### Now

- Prepare the [stable 1.9.0 promotion](development/stable-release-1.9.0-plan.md)
  from publicly verified [1.9.0rc1](1.9.0rc1-release-status.md). The
  [RC1 OpenSpec reconciliation](development/1.9.0rc1-openspec-reconciliation.md)
  confirms four existing archives and retains five evidence-dependent proposals.
  Stable 1.8.2 remains recommended until a separately accepted stable release.
- Retain stable 1.8.2's [accepted C1 documentation checkpoint](release-evidence-1.8.2.md#first-accepted-documentation-checkpoint-c1)
  by revision under the [promotion plan](development/stable-release-1.8.2-plan.md),
  with fresh publication, retention and public-byte checks for later revisions.
  The published package retains its accepted RC2 runtime. The [RC2 OpenSpec reconciliation](development/rc2-openspec-archive-review.md)
  archives three confirmed changes; five evidence-dependent proposals remain open.
- Use the three-table onboarding/SQLite rehearsal from
  [the feedback handoff](development/project-feedback-review.md) and track
  [1.8.2rc2 candidate acceptance](1.8.2rc2-release-status.md) separately from
  [stable 1.8.2 evidence](release-evidence-1.8.2.md). Historical 100k/1M/10M results retain their original source
  identity; they do not certify current-release capacity. Independent technical
  AI reviews are recorded in the PR; a human security audit and participant ETL
  pilot remain open. Use the [review scope](operations/external-review.md) and
  [pilot scorecard](getting-started/product-validation-pilot.md#pilot-scorecard).
- Maintain [stable 1.8.2](1.8.2-release-status.md) while
  retaining released configurable inference, exact DECIMAL, reviewed
  transformation and scalable generation contracts. The
  [parallel/streaming CSV guide](how-to/parallel-generation.md) describes the
  explicit opt-in options; shared profiling semantics and optional exact distinct
  counting retain source-independent privacy and bounded source access.
  Current 100,000/750,000-row CSV measurements retain their exact pre-release
  source identity; see the separate [1.8.0 baseline evidence](release-evidence-1.8.0.md).
  Historical [1.8.1 acceptance evidence](release-evidence-1.8.1.md) remains a separate record.
- Follow up on the remaining external `1.6.0` evidence gaps through the
  [OpenSpec work plan](https://github.com/wa-pis/agent-paranoid-android/tree/main/openspec/changes/external-feedback-1-6):
  historical Trino application authentication settings and external profile
  provenance. The numeric profiling, relational planning/utility, bounded
  statistics and CLI fixes are in 1.7.0. The [RC1 evidence](feedback-acceptance-1.7.0rc1.md)
  records where they were first accepted; its finite installed
  checks do not reproduce missing private inputs or the historical 401.
- Keep transformation evidence scoped to the measured routes and artifact.
  The archived OpenSpec records 36 target-size format combinations, three
  refusal checks and the trust-boundary review; this grants no data permission.
- Improve onboarding from pilot feedback. Versioned guides and four downloadable
  formats are already published; see [documentation versions](versions.md).
- Run product-validation pilots on development and analytics workflows.
- Address confirmed client defects, migration feedback and dependency maintenance.
- Monitor source/output consistency, portable business rules and MCP permissions.

## 2027 Product Direction

Reviewed on 2026-12-09 against the release evidence, public stability map,
source/output matrix and pilot guide. Focus on useful, deterministic test data
for developers, data engineers and AI clients. Enterprise adoption is an aim,
not an audited product status. Keep the local deterministic core independent
of AI providers; AI remains an optional advisor.

The supplied strategy is planning input, not a feature specification or release
approval. Dates, version numbers and targets below are provisional for one
maintainer with AI assistance; funding and external participant availability
are unconfirmed. Prefer pilot results and repeat use over stars or feature count.

### Delivery Order And Exit Criteria

| Window | Proposed line | Outcome and evidence required |
| --- | --- | --- |
| December 2026–March 2027 | 1.8.x | Close candidate/stable acceptance separately, triage active OpenSpec changes, fix confirmed client defects and retain signed/public artifact verification. A stable release needs no known blocking defect or confirmed unremediated critical vulnerability in supported routes. |
| January–June 2027 | 1.9.x | Validate onboarding and schema-only demand with pilots. Target a first useful validated dataset in under 15 minutes on the standard fictional scenario; record timing, help and actual client version. |
| April–September 2027 | 1.10.x | Measure current-source linked-table/business-rule workloads and resource forecast error before widening supported limits. |
| July–December 2027 | 1.x or 2.0 candidate | Complete independent human audit and compatibility review. Use 2.0 only for necessary incompatible public-contract changes, with migration guidance; a calendar or enterprise label alone does not justify it. |

Release windows overlap because maintenance continues. Each release still needs
its own OpenSpec scope, executable checks, exact-source independent review and
artifact acceptance. No new source access or transformation activation follows
from this roadmap.

### Next 30 Days: 2026-12-09 To 2027-01-08

- **P0 — release evidence:** retain the [verified 1.8.2rc2 candidate and
  documentation acceptance](release-evidence-1.8.2rc2.md) separately from
  [stable 1.8.2 package acceptance](release-evidence-1.8.2.md) and its
  [first accepted documentation checkpoint, C1](release-evidence-1.8.2.md#first-accepted-documentation-checkpoint-c1).
  Keep each later documentation revision bound to its own checks. Retain
  [verified 1.8.2rc1 evidence](release-evidence-1.8.2rc1.md) bound to its original
  artifact and recommend published stable 1.8.2.
- **P0 — reconcile work:** inventory top-level active OpenSpec proposals and
  distinguish shipped-but-unarchived work, unresolved evidence and proposed
  capabilities. Archive only after baseline/spec reconciliation. Keep a debt
  register with impact, owner, evidence and revisit trigger; inspect architecture
  cycles, public API boundaries, duplicated adapter logic and measured hotspots.
  Use the existing [stability map](reference/stability.md),
  [application boundaries](reference/application-boundaries.md) and
  [repository footprint diagnosis](operations/repository-footprint.md).
- **P1 — pilot usefulness:** use the existing three-table/SQLite rehearsal,
  clean-environment installation and [pilot scorecard](getting-started/product-validation-pilot.md#pilot-scorecard).
  Recruit external participants; record failed attempts and required help. A
  maintainer-run demo is not a participant pilot. Prioritize recurring errors.
- **P1 — one scenario first:** propose a bounded fictional banking scenario
  with accounts, transactions and balance checks. Require a reviewed DatasetSpec,
  structured rules, expected validation and seeded launcher. Add e-commerce,
  warehouse/SCD2, telecom and ERP scenarios only when useful to actual pilots.
- **P1 — fresh measurements:** retain the source-bound relational measurements
  below; review resource/disk limits before larger workloads. Retain failures
  and budget refusals; do not relabel historical 100k/1M/10M evidence as current
  capacity. Use [the evidence register](operations/performance.md).
- **P2 — schema-only usability:** the bounded [JSON Schema CLI](reference/cli.md#import-json-schema-local-unreleased)
  is merged in development main through [PR #815](https://github.com/wa-pis/agent-paranoid-android/pull/815),
  and is absent from published stable 1.8.2. SQL DDL import remains a separate
  local, metadata-only proposal: define dialects, unsupported constructs, limits
  and DatasetSpec mapping before implementation, without executing SQL or
  connecting to a source. SQL query files and SQL output are not DDL importers.
- **P2 — explain and validate:** draft a practical article/demo and collect
  feedback before publishing or submitting directory listings. Improve README
  positioning using measured outcomes, not enterprise or anonymity claims.

First P0 inventory slice: [dated OpenSpec triage and debt follow-up](development/roadmap-2027-triage.md). The report does not archive changes or close external evidence gaps.

2026-12-12 P0 follow-up: [query-boundary baseline reconciliation](development/query-boundary-archive-review.md) archives the two merged PR #748 changes with complete baseline coverage and preserved source bytes. External evidence remains open; the separate banking reconciliation is recorded below.

2026-12-27 P0 follow-up: [JSON Schema baseline reconciliation](development/json-schema-import-baseline-review.md)
adopts the four requirements and 16 scenarios merged into development main
through PR #815. The [archive disposition](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/archive/2026-12-27-import-json-schema-metadata/disposition.md)
retains the original checkpoints. Product-release acceptance remains separate;
published stable 1.8.2 does not include this command.

First P1 scenario implemented: [fictional banking reconciliation](https://github.com/wa-pis/agent-paranoid-android/tree/main/examples/banking), with a fixed seed, exact DECIMAL postings and independent saved-row balance checks. This is a repository example, not participant-pilot evidence.

The [banking baseline reconciliation](development/banking-baseline-review.md)
records complete requirement/scenario coverage and retained archival bytes.

2026-12-27 P1 follow-up: the [relational measurement](operations/performance.md#2027-roadmap-current-relational-measurement)
on source `6ec9ddbf60aa9d226203f81d4cf243665301e787` passed two repeats each at
1,000 and 10,000 rows per table, with saved-row FK/rule checks and resource
admission. A [retrospective, low-confidence storage comparison](operations/performance.md#retrospective-storage-estimate-check)
overestimated whole-bundle bytes by 71.35% and 51.07%, respectively; both observed
sizes were inside the summed ranges. These results cover one fictional workload
on that source, not PR #815's merge or a release artifact. CSV-only forecast error,
time/RSS/scratch forecast errors, larger workloads and external pilots remain open.

### Historical 1.9.0 Development Integration

The [preparation report](development/1.9.0-preparation.md) preserves its original
unmerged checkpoint. The [current source-bound reconciliation](development/1.9.0-baseline-reconciliation.md)
records all seven delivered PRs #819–#823, #825 and #826 on main
`53bc9ecb947e02f300dc5ed73b0a6a16903c5020`: validator allocation, exact-money
onboarding, resource evidence, seed-aware forecasts, bounded PostgreSQL DDL,
readiness documentation and Parquet scalar/column separation. #819 and #825
merged normally; the other five entered through #825's preserved history.

Exact-main independent agent review found no blocking issue. Its five push
workflows passed; the local release gate recorded 8,037 passed / 34 conditional
skips / 92.99% coverage. Rebuilt wheel/sdist base and optional Parquet checks
matched all 184 runtime Python payloads. These are source-qualified internal
1.8.2 development artifacts, not 1.9.0rc1 package acceptance or publication.

Normal archival reconciles the complete onboarding, DDL and identifier-forecast
requirements after reviewed delivery, preserving original proposal/evidence
bytes and historical unchecked task lines. The regenerated inventory retains
five changes with absent external/human/pilot evidence. Source-bound prior
resource/Parquet measurements keep their original SHA and uncertainty; no new
speedup, global complexity reduction or time/RSS/scratch forecast model is claimed.
This development reconciliation preceded candidate publication. Later
[1.9.0rc1 acceptance](release-evidence-1.9.0rc1.md) binds its own source and
artifacts; the historical development measurements above remain unchanged.
Stable 1.8.2 remains recommended.

### Current Candidate And Planning Disposition

The [historical 1.9.0rc1 preparation handoff](development/1.9.0rc1-readiness.md) adds the
corrected `5939563` development-1.8.2 gate and serialized `53bc9ec`/`f86e12b`
measurements without replacing the historical checkpoints above. PR #824 later
merged externally into main `36189ab4b3a432ac54a7676932ea782accdd7154`; the
benchmark baseline stays pinned. Completed candidate review, gates and installed
artifact acceptance are recorded separately in the
[candidate status](1.9.0rc1-release-status.md). PR #835 subsequently merged
externally into main `99f7812fde7619ee7316e9a6eb6ecbf495fbc83d`; its test-only
refactoring and planning document are included before final qualification.

The unmerged [planning PR #756](https://github.com/wa-pis/agent-paranoid-android/pull/756)
retains these dispositions; its original proposal and historical dates remain
historical evidence, not current delivery commitments.

| Planning item | Current disposition |
| --- | --- |
| P0 DDL, first-run onboarding and relational checks | Included in publicly verified 1.9.0rc1, with source/artifact evidence separate from historical workload measurements; participant-pilot acceptance remains open. |
| Baseline/archive reconciliation and P1 inventory guard | #827 and #828 are delivered in the accepted RC1 composition; the guard retains five proposals with six open external/human evidence tasks. |
| Bounded capacity progression | Retain 100K → 1M total rows across 5–10 tables as future gated work, with relationship shape, per-entity counts, rules, output format and resource admission defined before measurement. It is not supported capacity or completed evidence. |
| Proposed pilot metrics | First successful demo within 3 minutes, a useful validated scenario within 15 minutes, successful target ETL loads in at least 80% of pilots and at least 50% repeat use after 30 days remain **unaccepted hypotheses** requiring a real participant pilot. Record denominators, measurement conditions and operator help; fictional automated checks cannot accept them. |
| Dedicated 1.11.x integration/version window | Defer the version and integration-window choice to the owner and current planning. The proposed December 14, 2026 checkpoint and its 30-day dates are obsolete as current schedule commitments. |

The technical baseline/inventory items from #827/#828 are delivered. Any decision
to close #756 remains separate from this reconciliation and retains the planning
dispositions above.

### Capability And Scale Backlog

Published candidate 1.9.0rc1 includes the local, metadata-only JSON Schema 2020-12 importer
for flat, required, non-nullable boolean, bounded integer and bounded plain-string
fields. It saves a DatasetSpec candidate; generation remains a separate step.
Ordinary DatasetSpec scalar conversions apply, rather than strict raw JSON
Schema instance validation; boolean/integer summaries expose
`datasetspec_scalar_coercion`. See the [CLI contract](reference/cli.md#import-json-schema-local-unreleased)
and [canonical OpenSpec capability](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/specs/json-schema-import/spec.md)
for refusals and limits. The [reconciliation](development/json-schema-import-baseline-review.md)
and [archive disposition](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/archive/2026-12-27-import-json-schema-metadata/disposition.md)
close baseline/archive work for merged development; subsequent candidate
acceptance is recorded in its [release evidence](release-evidence-1.9.0rc1.md).
Stable 1.8.2 does not include this command; broader JSON Schema
support is uncommitted.

Broader SQL DDL import remains future usability work beyond the reviewed bounded
local importer in development main; ORM models and dbt schema.yml follow confirmed
demand. OpenAPI, registry/diff tools
and a plugin SDK require concrete integration cases. REST, a Web UI and
remote/distributed generation are deferred until demand justifies their attack
surface and operating cost. Existing CLI/Python/MCP adapters must keep shared
safety, generation and validation semantics.

Research target matrix, **not supported capacity or a benchmark result**. Rows
mean total generated rows across the dataset; each proposal must also state
per-entity counts, relationship shape, rules and output format.

| Total rows | Fields per row | Tables | Status |
| ---: | ---: | ---: | --- |
| 10,000 | 20 | 1 | Candidate smoke workload |
| 100,000 | 50 | 5 | Proposed relational workload |
| 1,000,000 | 50 | 10 | Proposed bounded scale workload |
| 10,000,000 | 100 | 20 | Research; review resources first |
| 100,000,000 | 100 | 50 | Exploratory only; not a release condition |

Record hardware, exact source/artifacts, seed/workers, profile/generate/validate
wall times, process-tree RSS method, output/scratch bytes and forecast error.
Use hard limits where available and state sampled-RSS limitations. Reject an
unsupported or unaffordable case instead of silently increasing runtime budgets.
Cycles, shared/composite PK/FK, global streaming rules, Parquet optimization and
Windows scalability each need explicit bounded contracts and determinism,
resource and integrity tests. Distributed generation remains low priority.

### Reliability, Effort And Product Measures

Maintain threat-model boundaries and regression tests for SQL/allowlist,
filesystem, MCP/metadata injection, disclosure, parsers and resource exhaustion.
Schedule a human audit when a reviewer and budget are secured; AI reviews and
CI do not count as that audit. Measure PII false-positive/false-negative rates
on approved fictional corpora with stated labels and limits. Formal privacy,
re-identification guarantees and differential privacy remain separate research.

Indicative effort split: reliability/security 25%, pilots/workflows 25%,
performance 20%, new features 15%, communication/community 15%. Rebalance from
actual maintenance cost and pilot evidence; these percentages are not staffing
or funding commitments.

Proposed 2027 targets: 5–10 external pilots, three repeat-using teams, five
reviewed fictional scenarios, one independent human audit and at least 90%
release coverage. Baseline adoption and scenario totals are not established;
create a dated evidence register before claiming progress. 100 stars/10 forks
are secondary outreach aspirations, not release gates or evidence of adoption.

## Next

- Keep the configurable inference matrix green as sources, formats and interfaces
  evolve. OpenSpec `configurable-inference-heuristics` records coverage for equivalent
  safe profiles across Python, CLI and MCP.

- Keep GitHub Pages as the primary documentation host with native mike versions,
  bilingual navigation/search and four verified offline formats. The maintainer
  cancelled the Cloudflare migration on 2026-11-01: it served the same MkDocs site
  rather than adding managed documentation features. Cloudflare publication and
  preview workflows are disabled; successful experiment evidence remains in the
  [operator record](development/cloudflare-pages.md). RTD is superseded and its
  project-build retirement is owner-managed. The GitHub Pages return passed main
  Documentation 41336088977, including public verification and retained versions.
  Cancelled/superseded hosting proposals are archived without accepting their deltas.
- Evaluate support beyond the shipped acyclic linked-table engine. Cycles,
  shared PK/FK identities and global rules are outside its supported scope;
  any extension needs separate bounded planning and review.
- Simplify CSV and database workflows using pilot feedback.
- Publish runnable examples and short case studies using synthetic fixtures.
- Improve diagnostics where users repeatedly need help.

## Later

- Source-row EAV pivot/unpivot remains deferred. Conditional formulas and
  source-free EAV modeling shipped in 1.7.0 (first delivered in rc1); transforming existing
  EAV rows requires a separate proposal for row cardinality, duplicate/null
  semantics, typed values, provenance and explicitly authorized source I/O.
  Neither source-free generation nor one-to-one transformation authorizes it.
- Consider monthly-date category inference and a separately reviewed configurable
  local-category ceiling. Neither is implemented; source-preservation defaults
  remain 20 non-sensitive values of at most 64 characters, with content checks.
- Add integrations only after demonstrated demand.
- Consider reporting and validation adapters for concrete workflows.
- Evolve public contracts through the compatibility and deprecation policy.

The finite fictional transformation/session campaign for stable `1.6.0`
completed with [explicit coverage limits](release-evidence-1.6.0.md).
That grants no dataset permission. Changed public activation still requires
matching specifications, executable evidence and independent exact-source review.

Unreleased 1.9 preparation: a bounded local
[PostgreSQL DDL importer](reference/cli.md#import-postgres-ddl-local-unreleased)
now saves reviewable DatasetSpec candidates from an explicit CREATE TABLE
subset, including exact DECIMAL and declared integer PK/FK. Independent UNIQUE,
composite keys and nullable columns are refused, not silently discarded. It
executes no SQL and requires no database or provider. Exact-source independent
review, full CI, baseline reconciliation and release acceptance remain separate
gates; this implementation is not an external pilot or a published release.
