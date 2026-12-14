# Roadmap

English · [Русский](ru/roadmap.md)

These are directions, not committed dates. Stable [1.8.1](1.8.1-release-status.md)
remains recommended. [1.8.2rc1](1.8.2rc1-release-status.md) packages relational
onboarding and container security updates as a separate preview.
Released capabilities include bounded parallel/streaming generation, capacity
forecasts, CPython 3.11–3.15, MCP, configurable inference and shared profiling
privacy. See the [release history](history.md) and supported scope before
planning new features.

## Now

- Use the three-table onboarding/SQLite rehearsal from
  [the feedback handoff](development/project-feedback-review.md) and track
  [1.8.2rc1 acceptance](1.8.2rc1-release-status.md) separately from a future stable
  1.8.2 decision. Historical 100k/1M/10M results retain their original source
  identity; they do not certify current-release capacity. Independent technical
  AI reviews are recorded in the PR; a human security audit and participant ETL
  pilot remain open. Use the [review scope](operations/external-review.md) and
  [pilot scorecard](getting-started/product-validation-pilot.md#pilot-scorecard).
- Maintain [stable 1.8.1](1.8.1-release-status.md) while
  retaining released configurable inference, exact DECIMAL, reviewed
  transformation and scalable generation contracts. The
  [parallel/streaming CSV guide](how-to/parallel-generation.md) describes the
  explicit opt-in options; shared profiling semantics and optional exact distinct
  counting retain source-independent privacy and bounded source access.
  Current 100,000/750,000-row CSV measurements retain their exact pre-release
  source identity; see the separate [1.8.0 baseline evidence](release-evidence-1.8.0.md).
  Current [1.8.1 acceptance evidence](release-evidence-1.8.1.md) remains a separate record.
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

Reviewed on 2026-12-14 against the release evidence, public stability map,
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
| December 2026–January 2027 | 1.8.x | Close candidate/stable acceptance separately, triage active OpenSpec changes, fix confirmed client defects and retain signed/public artifact verification. A stable release needs no known blocking defect or confirmed unremediated critical vulnerability in supported routes. |
| February–March 2027 | 1.9.x | Propose bounded PostgreSQL DDL import and validate onboarding with external pilots. Target a first useful validated dataset in under 15 minutes on the standard fictional scenario; record timing, help and actual client version. |
| April–June 2027 | 1.10.x | Measure current-source linked-table/business-rule workloads and resource forecast error before widening supported limits. |
| July–September 2027 | 1.11.x | Choose integrations from repeated pilot needs; record successful target loads and repeat use. |
| October–December 2027 | 1.x or 2.0 candidate | Complete independent human audit and compatibility review. Use 2.0 only for necessary incompatible public-contract changes, with migration guidance; a calendar or enterprise label alone does not justify it. |

Maintenance continues throughout these provisional windows. Each release needs
its own OpenSpec scope, executable checks, exact-source independent review and
artifact acceptance. No new source access or transformation activation follows
from this roadmap.

### Next 30 Days: 2026-12-14 To 2027-01-13

- **P0 — release evidence:** use [verified 1.8.2rc1 evidence](release-evidence-1.8.2rc1.md)
  before a separate stable 1.8.2 decision; retain the stable 1.8.1 recommendation.
- **P0 — first run:** correct report-path collisions, keep EN/RU instructions
  executable and retain reviewed rules during generation and repeat validation.
  Rehearse a clean installation and the existing three-table/SQLite workflow.
  Plan simpler access to the existing banking/e-commerce examples; packaged
  scenario demo commands are proposed, not shipped.
- **P0 — pilot usefulness:** use the existing three-table/SQLite rehearsal,
  clean-environment installation and [pilot scorecard](getting-started/product-validation-pilot.md#pilot-scorecard).
  Recruit external participants; record failed attempts, required help, target
  loads and repeat use. A maintainer-run demo is not a participant pilot.
- **P0 — PostgreSQL DDL proposal:** define a local metadata-only parser without
  executing SQL or connecting to a database. Specify bounded types, PK/FK,
  UNIQUE, NOT NULL, simple CHECK, unsupported-construct diagnostics, input limits
  and DatasetSpec mapping before implementation. SQL query files, SQL output and
  the DatasetSpec JSON Schema are not generic importers.
- **P0 — relational usefulness:** independently reconcile saved order/item
  totals and banking balances beyond foreign-key validity. Use existing ordinary
  generation rules; new cross-table or scalable behavior needs its own contract.
- **P1 — fresh measurements:** start with an affordable current-source 100k-total-row
  workload, then consider 1M total rows, 5–10 related tables and 30–50 fields.
  Include multilevel relationships, exact DECIMAL, aggregates and CSV/Parquet on
  supported routes. Independently validate saved output and record unsupported
  cases, failures, budget refusals and forecast error. Scalable routes do not
  support global rules; do not silently widen budgets or relabel historical
  100k/1M/10M evidence as current capacity. Use [the evidence register](operations/performance.md).
- **P1 — maintenance after the existing PR queue:** use the generated
  [OpenSpec inventory](development/roadmap-2027-openspec-inventory-current.json)
  and its CI freshness check. Archive only after baseline/spec reconciliation.
  Replace the duplicated manual active-ID roster after the queued integrations,
  preserving archive hashes, semantic checks and approval guards. Follow the
  [debt register](development/roadmap-2027-triage.md) when evidence identifies a
  concrete problem; do not repeat the completed finite architecture sweep.
- **P2 — explain and validate:** draft a practical article/demo and collect
  feedback before publishing or submitting directory listings. Improve README
  positioning using measured outcomes, not enterprise or anonymity claims.

First P0 inventory slice: [dated OpenSpec triage and debt follow-up](development/roadmap-2027-triage.md). The report does not archive changes or close external evidence gaps.

First P1 scenario implemented: [fictional banking reconciliation](https://github.com/wa-pis/agent-paranoid-android/tree/main/examples/banking), with a fixed seed, exact DECIMAL postings and independent saved-row balance checks. This is a repository example, not participant-pilot evidence.

The [banking baseline reconciliation](development/banking-baseline-review.md)
records complete requirement/scenario coverage and retained archival bytes.

### Capability And Scale Backlog

| Priority | Proposed work | Entry condition |
| --- | --- | --- |
| P0 | PostgreSQL DDL; first run; useful relational scenarios; pilots | Bounded proposal and executable acceptance criteria; no SQL execution for import |
| P1 | JSON Schema, dbt schema.yml, composite PK/FK, pytest integration | Confirm pilot needs, supported subsets and safety/compatibility contracts |
| P2 | ORM models, Web UI, REST | Demonstrated demand that justifies maintenance and attack surface |
| P3 | Distributed generation | Local supported workflows and measured resource limits first |

These are proposals unless linked to shipped evidence. OpenAPI, registry/diff
and a plugin SDK also need concrete cases. Existing CLI/Python/MCP adapters keep
shared safety, generation and validation semantics.

Research target matrix, **not supported capacity or a benchmark result**. Rows
mean total generated rows across the dataset; each proposal must also state
per-entity counts, relationship shape, rules and output format.

| Total rows | Fields per row | Tables | Status |
| ---: | ---: | ---: | --- |
| 10,000 | 20 | 1 | Candidate smoke workload |
| 100,000 | 30–50 | 5 | First proposed current-source relational benchmark |
| 1,000,000 | 30–50 | 5–10 | Next bounded benchmark, conditional on resources and supported rules |
| 10,000,000 | 100 | 20 | Research; review resources first |
| 100,000,000 | 100 | 50 | Deferred exploration; not a 2027 release condition |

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
release coverage. Product targets are a first successful demo within 3 minutes,
a useful validated scenario within 15 minutes, successful target ETL loads in at least 80% of pilots
and repeat use after 30 days in at least 50%. Require zero unresolved mandatory
rule violations in an accepted scenario. These are targets, not achieved results;
record absolute counts, denominators, timing conditions and required help,
especially for small samples. Baseline adoption and scenario totals are not
established;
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
