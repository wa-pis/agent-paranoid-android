# Changelog

All notable changes to this project are documented here.

## Unreleased

## [1.9.0] - Unpublished preparation

Version and release-documentation promotion of publicly verified 1.9.0rc3.
The accepted runtime, dependencies, public contracts and safety boundaries are
unchanged. No additional refactoring or feature is included. This entry is a
preparation record, not publication evidence; stable 1.8.2 remains recommended.
See [status](docs/1.9.0-release-status.md),
[release notes](docs/release-notes-1.9.0.md) and
[acceptance checklist](docs/release-evidence-1.9.0.md).

## [1.9.0rc3] - 2027-01-01

Published candidate; exact-source qualification and public package/image acceptance passed.
Corrects the release-documentation guard so numeric stable preparation can remain
unpublished while retaining verified 1.8.2 guidance. Application runtime is unchanged from
accepted RC2 except version metadata; dependencies and activation are retained.
Fresh exact-source and artifact acceptance passed; earlier results keep their
original identities. Stable 1.9.0 publication remains unauthorized. See [status](docs/1.9.0rc3-release-status.md) and
[release evidence](docs/release-evidence-1.9.0rc3.md).

## [1.9.0rc2] - 2026-12-31

Published candidate; exact-source qualification and public package/image acceptance passed.
Includes the bounded internal refactoring integrated in #845 and the #844
qualification repairs, with release-version documentation. Runtime and test
changes require a new candidate before stable promotion; public contracts and
migration guidance are retained. The [refactoring ledger](docs/development/deep-refactor-original-targets.md)
records implementation detail and the remaining program goals. Stable 1.8.2
remains recommended. See the
[candidate status](docs/1.9.0rc2-release-status.md),
[release notes](docs/release-notes-1.9.0rc2.md) and
[release evidence](docs/release-evidence-1.9.0rc2.md).

## [1.9.0rc1] - 2026-12-30

Published candidate; exact-source qualification and public artifact acceptance passed.
Stable 1.8.2 remains recommended. See the
[candidate status](docs/1.9.0rc1-release-status.md) and
[release notes](docs/release-notes-1.9.0rc1.md) for scope and limits. The
[qualification handoff](docs/development/1.9.0rc1-readiness.md) retains earlier
source-bound checks; final signed identity and public verification are recorded in
the [release evidence](docs/release-evidence-1.9.0rc1.md).

### Added

- Add local `import-postgres-ddl` to save a reviewable multi-table DatasetSpec
  from a bounded PostgreSQL CREATE TABLE subset without executing SQL or
  connecting to a database. Supports non-null scalars, integer PK/FK and simple
  numeric CHECK constraints; unsupported constraints fail explicitly. Generation
  remains a separate reviewed step. See the
  [1.9.0rc1 CLI contract](docs/reference/cli.md#import-postgres-ddl-local-unreleased).

- Add `import-json-schema` to save a reviewable DatasetSpec from a bounded,
  flat JSON Schema 2020-12 object with required, non-nullable boolean, integer
  and string fields. The command requires explicit entity, count, seed and
  a new JSON destination; generation remains a separate step. Saved specs retain
  DatasetSpec scalar conversions rather than strict raw JSON Schema validation.
  See the
  [CLI reference](docs/reference/cli.md#import-json-schema-local-unreleased).

### Changed

- Storage forecasts use the effective seed, identifier domain and pool to
  estimate identifier widths. Estimator revision 2 retains revision-1 report
  readability, invalidates older calibration caches and keeps low-confidence
  intervals and execution limits unchanged.

### Fixed

- Repair the fictional e-commerce walkthrough with exact DECIMAL money,
  reconciled order/item totals, independent SQLite checks and matching EN/RU
  instructions. Repeat validation preserves the generation report and reuses
  the same business rules. Existing example output must be regenerated.

### Security

- Check staged-file identity before and after atomic publication, and preserve
  another writer's replacement during temporary-file cleanup. This bounded
  protection rejects detected staging substitution without claiming a general
  filesystem transaction. Setup failures close the descriptor and leave an
  unverified temporary name untouched when ownership cannot be established.

### Migration

- Regenerate existing e-commerce example output before comparing exact-money
  totals. Keep the spec, business rules and recorded environment together when
  comparing seeded runs; byte identity across package versions is not promised.
- Recalibrate storage forecasts when moving to estimator revision 2. Earlier
  reports remain readable; their measurements retain their original source and
  do not qualify the new candidate.

## [1.8.2] - 2026-12-25

Published stable promotion of the accepted 1.8.2rc2 runtime. Exact-source and
artifact acceptance, GitHub/PyPI/container publication and public artifact
verification passed; see [release status](docs/1.8.2-release-status.md).
The first stable documentation checkpoint passed publication and acceptance;
its exact C1 revision and checks are recorded in the
[release evidence](docs/release-evidence-1.8.2.md).

This version and release-documentation update retains the candidate's fixes,
refactoring and fictional banking example. It adds no runtime behavior,
dependency, source-access or transformation activation change. The RC2 entry
below retains the accepted changes and their original release identity.

## [1.8.2rc2] - 2026-12-24

Published candidate with publicly verified artifacts. Stable 1.8.1 remains
recommended. See [candidate status](docs/1.8.2rc2-release-status.md) for exact
acceptance identities and post-publication documentation verification.

### Added

- Add a [fictional banking reconciliation example](examples/banking/README.md)
  with four accounts, 24 transactions and independent saved-row balance checks
  using exact `Decimal` arithmetic. It uses the existing serial generator;
  it does not add a banking integration or double-entry accounting engine.

### Fixed

- Reject relational-scenario inputs that reuse the same mutable key cell before
  changing caller rows; independent key cells retain their existing behavior.
- Clean the newly installed scalable output after a failed no-overwrite
  publication, without deleting a competing replacement destination.

### Security

- Reject local validation report destinations that alias the input specification,
  external business rules or an existing bundle entry, including hardlink aliases,
  even with `--overwrite`. Independent external report overwrite remains supported.
- Preserve competing standalone CLI profiles, inferred specifications,
  relationship reports, PostgreSQL SQL exports and validation reports unless
  `--overwrite` is explicit, including races at final installation. Direct
  Python helper replacement defaults stay compatible.
- Retain the original local or MCP Parquet profiling deadline through row-group
  and batch reads, footer statistics, safety checks, summary preparation and
  profile publication. Late runs publish no partial profile; a late CLI
  replacement restores its previous profile.
- Apply the original input deadline through ordinary CSV, JSON and Parquet
  validation reads, including JSON parsing, row inspection and end of file.
  Scalable Parquet reads retain their execution-policy deadline; late input
  cannot reach validation or its report.
- Keep ordinary/scalable CLI validation deadlines through report serialization
  and atomic publication, including rollback of late new or overwritten reports.
  MCP validation also keeps its invocation deadline through response preparation
  and report publication.
- Reject expired profile-to-spec inference before the next phase or atomic
  publication, retaining the original invocation budget through profile safety,
  planner scans and legacy-profile normalization. MCP publication also preserves
  destinations created concurrently after preflight.
- Keep the remaining invocation deadline and existing work-counter semantics
  throughout schema validation, value normalization and generated-row privacy
  checks. Coverage includes validation, generation and transformation batches,
  mixed/negative generation with optional reports disabled, combined reports
  and PostgreSQL SQL export.
- Apply the remaining invocation time and rule-work allowance during final
  validation of synthesized transformation output, rejecting exhausted runs
  before successful results or publication.
- Retain the operator-selected workspace boundary if its canonical root changes;
  later path resolution cannot acquire authority through a replacement symlink.
- Preserve safe transformation diagnostics and JSON errors when the CLI's
  existing `--json` and `--debug` abbreviations are used before the command.
  Malformed leading options, including rejected attached boolean values,
  also retain value-free errors and stop before command handlers.
- Exclude the vulnerable orjson backend from Trino installations by temporarily
  constraining the `trino` and `all` extras to Trino `>=0.330.0,<0.336.0` and
  Requests `>=2.32.4`. The reviewed Trino 0.335.0 client uses standard-library
  JSON and negotiates uncompressed results for safe concurrent queries; see the
  [compatibility policy](docs/reference/dependency-compatibility.md)
  before upgrading an existing Trino environment.
- Detach unexpected PostgreSQL query-profiling failures from driver exception
  objects while retaining the fixed public error message and cleanup behavior.
- Require the reviewed Bookworm `login` and `passwd` packages in the shared
  container runtime, retaining minimum-version checks for all three targets.

## [1.8.2rc1] - 2026-12-09

Candidate for relational onboarding and shared container security updates.
Stable 1.8.1 remains recommended. See
[candidate status](docs/1.8.2rc1-release-status.md) for acceptance and publication.

### Added

- Extend the fictional relational CSV example to customers, orders and order
  items, with an in-memory SQLite ETL rehearsal that checks relationships,
  calculated totals and temporal constraints using generated data only.

### Security

- Update all affected shared Bookworm glibc and util-linux binaries for
  CVE-2026-136270 and CVE-2026-53613, retaining exact package checks, non-root
  execution and vulnerability scans for all three container targets.

## [1.8.1] - 2026-11-30

Promotes the [publicly verified 1.8.1rc1](docs/release-evidence-1.8.1rc1.md)
with version and documentation changes only. Retains the candidate's shared
Bookworm PAM/zstd/zlib security updates and EN/RU documentation corrections.
Application behavior, locked dependencies, privacy and seeded generation are
unchanged. See [release status](docs/1.8.1-release-status.md) for publication
and exact-stable acceptance.

## [1.8.1rc1] - 2026-11-30

Corrective candidate for container security updates and EN/RU documentation.
Stable 1.8.0 remains recommended while candidate acceptance completes.

### Fixed

- Show Russian navigation and editing controls on Russian documentation pages,
  including search.
- Identify the English homepage correctly in the Russian homepage's language
  switch.

### Security

- Update the shared container runtime to fixed Bookworm PAM and zstd packages
  for CVE-2025-6020 and CVE-2026-124851, retaining version checks and image scans.
- Update the shared container runtime to fixed Bookworm zlib for
  CVE-2026-85091, with the same fail-closed package checks.

## [1.8.0] - 2026-11-25

Promotes the [publicly verified 1.8.0rc1](docs/release-evidence-1.8.0rc1.md)
with version and documentation changes only. Shared profiling/privacy, exact
CSV distinct counting and opt-in streaming generation retain the accepted
candidate's behavior and limits. See the
[release status](docs/1.8.0-release-status.md) before installing.

## [1.8.0rc1] - 2026-11-25

Candidate for shared profiling/privacy improvements and opt-in large CSV
generation. Stable 1.7.1 remains the recommended release.

### Added

- Add explicit `generate --stream-csv [--workers 1..4]` and Python `tiled-v1`
  generation for eligible synthetic CSV exports, alongside the released
  execution-policy engines. See the [candidate guide](docs/how-to/parallel-generation.md)
  for fallback, limits and the separate seeded stream.
- Add an optional `profiling` extra for streaming DuckDB/Arrow distinct
  counting when CSV digest sets exceed 1,000,000 entries. Small profiles retain
  Python sets; CSV counts no longer stop at the former distinct-value censor.

### Changed

- Infer column semantics from full-population counters and word-based name
  context. Weak SSN/card/token evidence stays sensitive while leaving semantics
  unknown without supporting context; row order does not affect inference.
- Advance folder caches to format 12 and authorized SQL query-source policy to
  1.2; query language and database access/work budgets are unchanged.
- Reuse normalized values and completed validation checks during eligible CSV
  export, preserving all safety gates, typed CSV/DECIMAL encoding and atomic
  publication.

### Fixed

- Retain released FLOAT validation for native decimal scalars, including Parquet
  inputs, while rejecting non-finite values and preserving privacy checks.
- Compute CSV integer quantiles without premature FLOAT rounding and preserve
  constant endpoints, preventing fabricated sensitive numeric summaries.
- Preserve exact integer comparisons and aggregate results beyond FLOAT
  precision, and order native formulas, aggregates and repairs by their shared
  dependencies. Cycles fail before publication.

### Security

- Enforce captured MCP invocation deadlines before configuring native work or
  starting configured SQL capture, even while the generation deadline is live.
- Remove unused per-cell distinct digest retention from native transformation
  profiling while retaining privacy evidence and bounded samples. Omitted
  distinct counts remain unknown, without changing exact CSV counting.
- Apply shared sensitivity checks to computed folder CSV numeric summaries and
  suppress protected distributions before publication or caching.
- Apply sensitive numeric-summary and categorical-content guards across source
  variants. Keep alias provenance sensitive, strict source limits, bounded
  private distinct scratch and reviewed `numeric_measure`/transformation scopes.

### Migration

- Reprofile saved source artifacts and review the resulting specification;
  older folder caches are recomputed and existing approved plans are not
  silently rewritten. Install the optional `profiling` extra when exact CSV
  distinct counting exceeds the in-memory threshold.

## [1.7.1]

Corrective release for valid CLI inference configuration files and safe MCP
recovery guidance when profiling metadata is unavailable.

## [1.7.1rc1]

### Fixed

- Accept valid inference options in CLI files even when long Unicode selectors
  are escaped in JSON, within the bounded configuration size.
- Show safe recovery guidance when MCP spec inference lacks required profile
  metadata, without exposing profile values or SQL.

## [1.7.0] - 2026-11-15

Promotes the verified 1.7.0rc4 runtime. Changes since 1.6.0 include bounded
scalable generation and capacity forecasts, CPython 3.15 support, configurable
inference, local Parquet profiling in generator MCP and safer CSV recovery.
The source-free generation and local human approval boundaries remain in force.

## [1.7.0rc4]

Configurable inference, local Parquet profiling and safer recovery. Stable
1.6.0 remains the recommended default.

### Added

- Allow scoped inference rules and confidence floors in Python, CLI and MCP.
  The resulting specification records the options digest, winning rules and
  threshold effects for review.

- Add generator MCP `profile_parquet` for local workspace files. It writes a
  safe JSON profile for review-first planning and returns counts and a relative
  path. Parquet support uses the existing optional extra.

### Fixed

- Scope CSV folder caches to their source identity and category policy.
- Bind CSV plans to the parsed source bytes and verify exact generated bundles
  during recovery. Interrupted workspaces without a manifest-bound checkpoint
  require a new plan.
- Check cumulative Parquet metadata budgets before decoding each input file.

### Security

- Update the documentation lock to Soup Sieve 4.1 to remove vulnerable CSS
  selector parsing and matching versions. The docs toolchain requires Python
  3.11.5 or later; the package runtime requirement is unchanged.

- Bump locked `opentelemetry-api` to 1.45.2 for
  [CVE-2026-126360](https://github.com/open-telemetry/opentelemetry-python/security/advisories/GHSA-mf5v-w3w3-f6cg).

- Refresh pinned CI, release, signing and container login actions.

## [1.7.0rc3] - 2026-11-08

Python 3.15 compatibility and bounded parallel generation of related tables.
Stable 1.6.0 remains the recommended default.

### Added

- Add explicit `scalable-relational-v1` for bounded source-free many-to-one and
  one-to-one DAGs, including chains, multiple parents and nullable references.
  Streamed generation/recovery proves synthetic key assignments without loading
  parent tables. Existing `scalable-v1` remains independent-table only.
- Calibrate supported linked graphs as a whole under existing sample budgets;
  changing engines requires review of the new specification fingerprint.

### Changed

- Support standard CPython 3.15 alongside 3.11–3.14, with updated native
  dependency locks and isolated base/extra installation checks.
- Allow GigaChat SDK 0.2.4 in the optional advisor extra while retaining the
  0.2.3 minimum, bounded metadata-only requests and local review requirements.

## [1.7.0rc2] - 2026-11-08

Capacity forecasts and opt-in scalable synthetic generation. Stable 1.6.0
remains the recommended default.

### Added

- Forecast CSV/JSON/Parquet bytes, logical database payload and approximate
  PostgreSQL heap storage; opt-in bounded synthetic calibration adds time ranges.
- Opt-in `scalable-v1` streams distinct independent-table datasets with explicit
  generation budgets and up to four processes. Policy changes require renewed
  plan review; legacy seeded generation and database read limits are unchanged.

### Changed

- Keep GitHub Pages as the primary documentation host after the Cloudflare
  experiment; retain versioned guidance, four offline formats and historical
  documentation identities.

### Security

- New container builds require fixed APT 2.6.2 packages for CVE-2026-109518;
  package download retries are disabled while upgrading the pinned base.
- Future container builds install Bookworm's fixed OpenSSL3.0.22 security
  packages for CVE-2026-84782 across all three targets. Existing signed release
  images remain immutable. Locked audit tooling updates MessagePack to1.2.3
  for CVE-2026-114613; this dependency is not added to application runtime.

## [1.7.0rc1] - 2026-10-25

First release candidate for the feedback-driven 1.7 series. Stable 1.6.0
remains the recommended default. Historical Trino 401 and profile-provenance
reports remain unconfirmed; no live server acceptance is claimed.

### Added

- Complete English/Russian Trino MCP username/password setup, including protected
  secret injection and a macOS Keychain launcher. RC documentation now retains
  an exact version directory while keeping the verified stable site unchanged.

- Reviewed `relational_scenarios` support exact synthetic orphan counts and generated-parent fan-out, with mandatory reconciliation and count-only requested/observed evidence. Expected invalid datasets remain invalid; omitted declarations preserve existing seeded behavior.

- Add reviewed typed conditional formulas with explicit skipped evidence, bounded disjoint EAV branches and a source-free runnable example.

- CSV profiles retain optional finite numeric-storage evidence without clearing
  phone sensitivity. Reviewed `infer-spec --decimal-fields` mappings can supply
  independent synthetic `numeric_measure` ranges for eligible CSV measures.
  Protected names and key bindings remain excluded; folder caches move to format 8.

- Parquet profiling computes bounded non-null distinctness during the existing
  sensitivity scan, with exact, lower-bound and unknown evidence. It preserves
  source-value suppression and does not infer keys or identifier pools.

- Hash-bound validation `utility` evidence separates executed, undeclared and
  skipped relational/temporal checks, includes generated temporal check counts,
  and keeps unmeasured source integrity and unmodeled relationship counts unknown.

- `discover-relationships PROFILE --output report.json` exports bounded,
  metadata-only foreign-key/temporal hypotheses for human review, without
  database/provider access or relationship activation.

- `infer-spec --entity-count ENTITY=COUNT` supports unequal reviewed table sizes
  without changing `--count`; optional `--max-total-rows` rejects oversized
  inference plans before specification publication. The same options are
  available on the direct inference and artifact APIs.

- Add Russian documentation under `docs/ru/`, page language switching and
  bilingual handbook exports, retaining verified 1.6.0 examples.

- Versioned documentation on GitHub Pages using mike, with separate development
  guidance and PDF, standalone HTML, Markdown and offline-site downloads.
  Documentation revisions remain distinct from package versions.
- Complete annotated business-rules example with a runnable DatasetSpec,
  condition/formula/aggregate/scenario reference and a generated standalone
  JSON Schema checked against the runtime contract.

### Changed

- SQL query profiling combines up to eight column summaries per trusted SELECT,
  preserving aggregate evidence and existing invocation/scan limits while reducing
  repeated derived-query requests. Table profiling and local-category queries
  retain their existing execution paths.

- Refresh agent prompts and both portable skills for current CLI/MCP planning,
  exact-spec review, recovery and local transformation approval. Wheels now
  include prompt templates alongside complete skill metadata and references;
  see [agent guidance](prompts/README.md).
- Shorter task-oriented documentation, a dedicated transformation guide, and
  historical release/RC material behind a maintenance index. Existing URLs and
  legacy anchors remain available.

### Fixed

- Relational scenario allocation ignores rejected relationships when selecting
  cardinality, matching the reviewed active relationship.
- Date/time ranges whose supplied partial bound conflicts with a default endpoint
  now reject with an explicit-bounds recovery hint instead of silently clamping.

- Datetime sampling uses an exact whole-second span so very long fractional
  intervals cannot round a generated value above the reviewed upper endpoint.

- Local category validation stops at its configured ceiling instead of exhausting
  an iterable, rejects untyped limits, and checks SQL category scope before
  row-count aggregates. Existing preservation defaults and content checks remain.

- Trino SQL-query profiling and shared SQL aggregate profiling detach untyped
  driver and TLS failures from public
  errors, preventing retained secret-bearing exception context. Existing CLI
  error categories and output files are preserved.

- PostgreSQL profiling recognizes declared integer/string primary keys without
  an `id` suffix and generates fresh synthetic keys. Composite keys, including
  partially allowlisted keys, reject before aggregate scans; unsupported native
  key types require a reviewed specification.

- CSV profiling no longer admits NaN, infinity or overflowing exponents as
  numeric statistics; mixed columns retain conservative type and privacy checks.
- Generation option errors now explain that valid, edge and load-test modes
  reject a nonzero invalid ratio and offer removing the ratio as a recovery.

### Security

- Update the locked development audit dependency filelock to 4.2.4 to resolve
  CVE-2026-112940, CVE-2026-112913 and CVE-2026-112907.
- Update the locked OpenTelemetry API to 1.45.1 to resolve CVE-2026-114603
  in bounded tracestate parsing; retain the existing optional dependency ranges.
- Update the locked certifi CA bundle to 2026.10.19 to resolve
  PYSEC-2026-4320; retain verified TLS and the existing dependency ranges.

## [1.6.0] - 2026-10-17

Stable promotion of the publicly verified `1.6.0rc5` runtime, including the
accepted changes since `1.5.0`. Signed publication and public verification
completed; see [stable evidence](docs/release-evidence-1.6.0.md). The RC entries below retain
their original history; the final behavior is summarized here.

### Added

- One reviewed DatasetSpec contract across ten source routes, CSV/JSON/Parquet/SQL
  output, all seven field types, generation settings and portable business rules.
  Saved multi-entity profiles can generate every supported output; generated SQL
  INSERT bundles can be revalidated without executing SQL.
- DatasetSpec `1.1` exact DECIMAL generation up to precision 38, profile inference,
  bounds, formulas and aggregates, including target-scale HALF_UP rounding.
  Legacy `1.0` specifications remain readable.
- Valid boundary generation with `edge`, bounded `load_test` generation (default
  ×10; an explicit count sets the exact volume), and complete output-folder
  replacement with rollback on handled generation/publication failures.
- CLI `profile-parquet`, clearer relationship diagnostics, and explicit rejection
  of conflicting links and incompatible field types.
- Portable embedded business rules across Python, CLI, MCP and reviewed agent
  workflows, with formula assign/check modes, assignment audit counts and
  null/range conditions.
- MCP tool/permission documentation, specification inspection and recovery
  guidance, plus configurable bounded invocation deadlines.
- Separately selected one-to-one transformation and common saved-profile
  workflows, with local-terminal preservation approval and workspace-confined
  MCP consumers. Configured PostgreSQL/Trino sessions capture once, consume frozen
  snapshots without reconnecting, and enforce expiry, admission and cleanup.
  Their [separate acceptance campaign](docs/acceptance-matrix.md) remains explicit;
  synthetic generation never inherits permission to copy source rows.

### Fixed

- Avoid inferred relationships between unrelated identifier domains; enforce
  declared bindings, reference resolution and parent-key cardinality.
- Preserve exact decimals, wide identifiers, null versus empty text, timestamp
  offsets and deliberately invalid cells through supported artifact round trips.
- Preserve input specifications/rule files during folder replacement, honor
  explicit mode/count overrides, and retain cumulative validation/output budgets.
- Align RC5 guides on DatasetSpec 1.1, folder replacement, portable business rules
  and registered CLI/MCP workflows, retaining local approval requirements and
  legacy artifact distinctions.

### Security

- Project only supported safe metadata into advisor requests and reject opaque
  distribution metadata; preserve fingerprint binding and local review.
- Bound DECIMAL expansion, parsing, rule work, serialization and database access;
  redact backend errors and enforce sensitive-target/rule-literal checks even
  when optional reports are disabled.
- Require verified PostgreSQL TLS by default. Local insecure access remains an
  explicit opt-in; no agent or MCP operation can issue preservation consent.

### Migration

- Regenerate fixtures affected by changed seeded string identifiers or independent
  key domains; reproducibility is bound to the recorded version and environment.
- Read marked CSV bundles with `backslash-null-v1` decoding and marked Parquet
  scalar columns using `apa.scalar_encoding` metadata. Direct format readers must
  honor those encodings to restore nulls and controlled-invalid values correctly.
- Mixed/negative CLI generation retains representable controlled-invalid output
  with `validation_failed` and exit 1; valid/edge/load generation still fails
  closed on unexpected violations. Review the
  [migration guide](docs/reference/generation-contract-migration.md).

## [1.6.0rc5] - 2026-10-16

### Added

- MCP permission reference with the complete tool inventory, filesystem/network/database rights, client review policy and local preservation approval boundaries.
- A documented source/output matrix with one reviewed DatasetSpec contract for every source, field type, setting and business rule.
- Revalidation of generated SQL INSERT bundles without executing SQL, and multi-entity saved-profile generation in all output formats.
- Reviewed exact DECIMAL inference ranges and field-scoped numeric measure semantics.
- Coarse numeric zero/subunit prevalence, formula check-only mode, assignment audit counts, and null/range conditions.
- Portable business rules in DatasetSpec across Python, CLI, MCP, agent workflows and all output formats.
- Exact DECIMAL formulas, bounds, conditions and aggregates, including native constraints, target-scale HALF_UP rounding and revalidation.

### Fixed

- Preserve null versus empty text and spreadsheet-safe strings in marked CSV bundles; retain custom output filenames through manifest entity mappings.
- Normalize boolean/date operands consistently for reloaded business and native conditional rules.
- Preserve wide integer identifiers, mixed timestamp offsets and explicit malformed negative cells in marked Parquet scalar encodings.
- Restore provider schema generation on the minimum supported Pydantic 2.7.
- Preserve Trino DB-API decimal precision/scale and small FLOAT generation values.
- Report formula assignments outside reviewed numeric generation bounds.
- Reset saved invalid ratios for explicit valid/edge/load mode overrides and show CSV mode choices.
- Keep reviewed business reports covered by artifact hashes and retain cumulative work/deadline limits through validation and output publication.
- Preserve input rule files when replacing an output folder or resolving aliased output paths.
- Start the disposable PostgreSQL example through TCP when the packaged Unix socket directory is unavailable.

### Security

- Apply sensitive-target and rule-literal checks to row and aggregate formulas even when optional reports are disabled.
- Reject excessive DECIMAL text expansion before validation or CSV, JSON, Parquet and SQL serialization, including controlled-invalid Parquet cells.

See [RC4 feedback disposition](docs/rc4-external-feedback.md) for contracts and limits.

## [1.6.0rc4] - 2026-10-13

### Added

- Generate valid boundary cases with `edge` and bounded load datasets with `load_test` (default ×10; explicit count overrides).
- Replace complete DatasetSpec output folders with `--overwrite`, preserving previous output when generation or publication fails.

## [1.6.0rc3] - 2026-10-13

### Added

- Profile one Parquet file from the CLI with `profile-parquet`, then infer a
  generation specification from its safe JSON metadata.
- Report declared relationship counts, reference resolution and parent-key
  cardinality without exposing key values.

### Fixed

- Avoid false CSV links between unrelated identifiers sharing numeric values,
  require matching descriptive field names/types and explicit review for
  ambiguous parent domains, and invalidate previous folder profile caches.
- Reject conflicting child-field relationship bindings and incompatible field
  types before generation. Report zero checks when no active links are declared.
- Accept and preserve bounded literal SQL `LIMIT` values from 1 through 1000
  in the single-table query profiling subset.
- Explain that `--overwrite` applies to single-entity file bundles and reject
  it for DatasetSpec folder generation instead of ignoring it.

### Migration

- Dataset generation now rejects the previously ineffective `edge` and
  `load_test` modes. Use `valid`, `mixed` or `negative`; use `--count` for load volume.
- Independent specifications do not imply cross-table links. Declare links in
  one DatasetSpec and generate the entities together.


## [1.6.0rc2] - Prospective candidate

### Added

- Provide a generator-only MCP quickstart with fictional inputs, exact tool
  calls, specification review, and corrective recovery guidance.

### Changed

- Clarify MCP planning, inspection, approval, and recovery descriptions so
  assistants follow human review and workspace state before generating files.

### Security

- Detach unexpected MCP 1 failures before returning tool errors, as
  already done for MCP 2; keep safe cleanup and resource-budget diagnostics.

## [1.6.0rc1] - Prospective candidate

### Security

- Project advisor-bound metadata through supported semantic fields before
  external transport; omit opaque condition members, unused constraint data,
  identifier prefixes, pattern text and auxiliary local annotations. Canonical
  dates and formulas retain their meaning. Local review fingerprints and
  immutable settings remain bound when proposals return.

- Reject opaque or unsupported field distribution metadata before imported
  profiles or specifications reach advisor/provider requests. Empty metadata
  and supported typed distributions remain valid.

### Added

- Add `transform-batch query-execute` to the 1.6 RC composition to review one frozen
  capture, uses existing local preservation approval and retains validated
  output after temporary-input cleanup. Trino capture capacity is scoped to
  explicit transformation limits without changing ordinary profiling defaults.

- Add administrator-configured PostgreSQL/Trino capture for the common transformation
  workflow, with frozen policy checks, shared limits and owned temporary
  snapshots consumed by candidate CLI/MCP interfaces without reconnecting.
  The runtime generator MCP `configured_query_session` tool reuses the same
  capture across requests, with local-only exact receipt issuance, bounded
  expiry/admission and shutdown cleanup. Final release acceptance remains required.

- Closed candidate Trino capture shares the owned SQL process supervisor with
  PostgreSQL, retaining cumulative metadata/capture budgets and bounded result
  IPC; final release acceptance remains required.

- Bound typed Trino transformation streaming with the existing client and shared strict native-value checks.

- Support exact UTC microsecond timestamp substitution in native transformation; naive timestamps and other Arrow timestamp encodings remain rejected.

- Add a supervised PostgreSQL transformation-capture path that resolves the
  configured optional driver inside the existing supervised worker. Synthetic
  isolation tests do not certify live access.

- Configure the generator MCP invocation deadline with `TEST_DATA_AGENT_MCP_MAX_INVOCATION_SECONDS`; transport and services capture the same finite setting at startup.

- Add the common saved-profile workflow for create/review/local
  approval/validate/execute, with explicit shared budgets, exact snapshot binding
  and metadata-only MCP consumption in the 1.6 RC composition. Independent
  final-SHA safety review and release gates remain required.

- Add separately selected local transformation execution, controlling-terminal
  preservation approval, and a workspace-confined MCP execution consumer using
  the same saved policy and exact reviewed snapshot. Ordinary generation remains
  source-free; this candidate is not yet a published release.

- Add read-only MCP `review_transformation` for saved local behavior policies,
  with the same value-free review and snapshot digest as CLI `transform-review`.

- Profile single-table SQL sources with `SUM`, `COUNT`, `MIN`, `MAX`, `AVG`
  and explicit-column `GROUP BY`. Existing allowlists and budgets remain;
  aggregate profiles require an explicitly authored generation specification.

- Add DatasetSpec `1.1` for explicitly reviewed source-free DECIMAL ranges up to
  precision 38, with exact seeded generation and CSV/JSON/SQL/Parquet output.
  Legacy `1.0` remains readable; exact profile inference and decimal formulas
  remain unavailable.
- Retain declared Parquet/PostgreSQL/query DECIMAL precision and scale as
  metadata-only profile evidence. Reviewed generation bounds remain required.

### Fixed

- Retain validated PostgreSQL no-row result numeric precision/scale as metadata; reject malformed declared shapes without rounding or fetching rows.

- Reject CSV rows wider than their header in the shared reader before retaining rows or profiling samples; preserve missing-field padding.

- Preserve the safe cleanup-incomplete warning through common transformation CLI and MCP2 errors so operators can inspect retained artifacts before retrying.

- Bound saved batch profile external recaptures to their admitted byte lengths before allocation; reject source growth before reading or publishing.

- Enforce trusted bootstrap byte ceilings before reading transformation batch profiles and single-input policies, preserving saved source-budget overrides.

- Detach formula and query-source parser exception state; omit rejected cell values from standalone business-validation reports.

- Replace malformed SQL parser and tokenizer diagnostics with a fixed detached error so query literals cannot enter direct errors or supported MCP responses.

- Bound actual source-fingerprint bytes and local/MCP deadlines; stream folder inventories under file-count and time limits before sorting, including cache and dataset validation paths.

- Reject spreadsheet formula-capable string cells and headers in transformation CSV output before publication, preserving exact accepted replacement text.

- Mask entire safe-select maps with string keys to prevent leaking source data through nested keys.

- SQL query inputs reject FIFOs before blocking reads; regular-file behavior remains unchanged.

- Encode selective transformation Parquet output in 1024-row groups instead of retaining a second full normalized dataset; preserve timestamp-offset and source-reuse checks.

- Retain intentionally invalid mixed/negative output and validation evidence
  where the selected format can represent it; CLI routes report
  `validation_failed` and exit 1 rather than successful validation.
- Keep absent Parquet null/distinct metrics unknown; bounded local sensitivity
  inspection cannot turn an incomplete scan into proof of safety.

- Accept exact synthetic identifier tokens on email, phone and SSN identifier
  fields without weakening ordinary sensitive-field format checks.
- Inspect native numeric and binary Parquet sensitivity conservatively within
  the configured local profiling deadline; report identity-mismatch cleanup as
  incomplete without deleting replacement paths.

- Describe all supported local snapshot formats in `transform-review` help;
  query-result review reads an existing captured envelope without DB access.

- Separate generated identifier domains across entities and fields, while
  retaining declared foreign-key assignments and seeded replay. Regenerate
  identifier fixtures: seeded values and string identifier format have changed.
- Publish generated datasets into existing empty directories even when directory
  reads update access timestamps; retain path-replacement checks and file-change
  detection during publication and rollback.

### Security

- Reject seeds outside signed 64-bit range before generation allocation; persisted nonnegative seeds are capped at 2**63-1. Existing bounded seeds retain deterministic identifiers.

- Bound ordinary Trino category projections before driver return and reject
  oversized sentinels before publishing a category or sensitivity summary.

- Bound local-category value projections in PostgreSQL table and PostgreSQL/Trino
  query profiling before driver allocation; reject oversized domains without
  filtering categories or truncating values.

- Suppress binary and unsupported returned values and nonnumeric map keys on
  opt-in Trino safe-select before MCP serialization. Numeric and temporal
  scalar compatibility and existing depth/value budgets remain enforced.


- Default PostgreSQL connections to `verify-full`; require explicit local insecure opt-in for weaker TLS modes before resolving credentials. Configure a trusted CA and certificate hostname when migrating from the former `require` default.

- Bound native constraint solving and rule validation inside their loops; share
  cumulative evaluation/deadline budgets and account for quadratic negative
  foreign-key and aggregate work before application.

- Apply shared allocation preflight to direct generation, SQL export and transformation synthesis; bound string construction before allocation.
- Bound cumulative local inference work and check local/MCP deadlines inside rule and relationship loops.
- Reuse pre-conversion nested Arrow inspection for Parquet profiles and dataset reads.
- Bound logical YAML alias expansion and reject recursive aliases before model construction, including private synthesis policies.


- Carry inherited MCP deadlines through CSV profiling, generation and rollback-safe publication; reject expired profile output before atomic replacement.

- Read dataset Parquet in bounded batches; enforce cumulative decoded bytes, dictionary expansion, nested cells and cell sizes before Python row conversion.

- Bound formula operands and intermediate results; reject oversized string/byte repetition and concatenation before allocation.

- Mask local category values and predicates before OpenAI transport using the shared provider privacy boundary.

- Preserve physical SQL-column disclosure authorization through aliases; reject derived local categories and sensitive integer category values.

- Reject Trino formula and aggregate-mapping residuals over sensitive-name
  value operands before executing a query.

- Inspect canonical numeric forms in folder CSV profiling and bind cached
  source categories to the current field authorization; invalidate older caches.

- Bound audit-log verification reads before parsing oversized records.

- Apply one explicit replacement contract to all fields, including sensitive
  mapped permutations. Keep sensitivity notes value-free and mapped values only
  in selected local mixed-origin artifacts. Direct preservation still requires
  non-sensitive decisions and local approval; MCP never returns mapping values.

## [1.5.0] - 2026-09-23

### Changed

- Promote the accepted `1.5.0rc1` runtime with no further behavior or dependency
  changes: CSV generation fixes, MCP 2 and OpenAI 3 compatibility, and privacy
  corrections verified during candidate review.

### Migration

- Upgrade the MCP extra to `mcp>=1.28.1,<3.0.0` and regenerate seeded string
  fixtures. Review conservative classification of positive phone-shaped numeric
  values; the complete compatibility and security notes remain under `1.5.0rc1`.

## [1.5.0rc1] - 2026-09-23

### Changed

- Support MCP SDK 2.x alongside 1.x, using the locked 2.2.0 server and JSON-RPC
  interfaces while retaining the bounded stdio transport and per-request budgets.
- Support OpenAI SDK 3.x for the optional advisor, with 3.18.0 locked and
  offline request/response and redaction coverage; retain the 2.46.0 minimum.

### Fixed

- Preserve random suffix space in short synthetic string patterns.
- Repair CSV generation for long entity names, repeated string identifiers,
  decimal amounts and timestamps with spaced timezone offsets. Preserve
  explicitly reviewed, validated local CSV categories.
- Track bounded distinct fingerprints beyond the CSV frequency sample;
  exhausted tracking budgets do not certify primary-key uniqueness.

### Security

- Keep decimal/exponent-formatted identifiers sensitive and omit ranges for
  sensitive CSV fields. Only negative non-integral fixed-point values are
  exempted from the permissive phone pattern.
- Detach unexpected MCP 2 tool exceptions before SDK logging and return a
  fixed tool error. Retain argument-validation redaction and transport limits.
- Install the fixed Bookworm PCRE2 runtime package in all three container
  targets; retain blocking vulnerability scans.

### Migration

- MCP installs now require `mcp>=1.28.1,<3.0.0`. The former 1.0.0 lower
  bound lacked FastMCP and request metadata required by bounded stdio.
  Upgrade the MCP extra; do not disable transport budgets for older SDKs.
- Regenerate seeded string fixtures to adopt the `synthetic_` prefix. Profile
  and specification schemas remain unchanged.

## [1.4.0] - 2026-09-07

### Changed

- Publish the accepted `1.3.2` generation and validation runtime under the
  requested minor version `1.4.0`. This is a version- and documentation-only
  release; it adds no new application behavior, public API, or dependencies.
- Retain the generation-contract corrections and migration guidance introduced
  in `1.3.2`; upgrades from that release require no additional contract migration.

## [1.3.2] - 2026-09-07

### Fixed

- Apply formulas in dependency order and ignore rejected rules and relationships.
- Preserve nullable foreign keys, reject missing required identifiers, and
  respect complete string length bounds.
- Stop valid-mode generation before publication when constraints or business
  rules fail, including when report sections are disabled.

### Security

- Validate actual row privacy during revalidation and after business-rule
  mutation; generated numeric strings cannot bypass the privacy gate.

### Changed

- Promote the publicly accepted `1.3.2rc2` corrections with version and
  documentation changes only. Application code and dependencies are unchanged
  from the accepted candidate.

### Migration

- Regenerate affected seeded fixtures and review the
  [generation contract migration](docs/reference/generation-contract-migration.md)
  for stricter valid-mode acceptance and changed formula, key, and string values.


## [1.3.2rc2] - 2026-09-07

### Changed

- Reissue the corrective candidate after a release-validation test correction;
  application behavior, public contracts and dependencies are unchanged from
  `1.3.2rc1`.

## [1.3.2rc1] - 2026-09-06

### Fixed

- Evaluate dependent formulas in dependency order and exclude rejected rules
  and relationships from generation and validation.
- Preserve nullable foreign keys, reject missing required identifiers, and
  honor the complete configured string length.
- Reject unsatisfied valid-mode generation contracts before publishing output,
  including failures introduced by business rules and disabled report sections.
- Align Python package maturity metadata with the release phase: stable builds
  declare `Production/Stable`, prereleases declare `Beta`, and wheel plus
  source-distribution validation rejects mismatches before PyPI publication.

### Security

- Check row privacy during standalone validation and after business-rule
  application, using the same synthetic-value policy as generation.

### Migration

- Regenerate affected fixtures after upgrading: formula order, nullable keys,
  and string lengths can change seeded values. Valid-mode output that previously
  carried a failed report is now rejected before publication. See
  [generation contract migration](docs/reference/generation-contract-migration.md).

## [1.3.1] - 2026-08-22

### Changed

- Promote the publicly accepted RC2 documentation, package-discovery,
  build-tool, and workflow maintenance to stable `1.3.1` without changing
  application behavior, public APIs, dependencies, packaging, containers, or
  security boundaries.
- Simplify product onboarding and documentation navigation while retaining the
  complete CLI, database, provider, privacy, and release references.

### Fixed

- Use the audited Hatchling build pin and frozen lock entry included in RC2.
- Run the full release gate in a no-publish Ubuntu artifact preflight so the
  accepted wheel and source-distribution digests match the publishing platform.

## [1.3.1rc2] - 2026-08-22

### Fixed

- Add a no-publish Ubuntu artifact preflight that runs the full release gate and
  records exact candidate wheel and source-distribution digests before tag
  creation, plus manual CI and container validation dispatches for exact-commit
  evidence when a push event is unavailable.
- Supersede failed `v1.3.1rc1`, whose release workflow stopped before GitHub
  Release or PyPI publication when locally generated macOS digests differed
  from the Ubuntu runner build; container publication was canceled before push.

## [1.3.1rc1] - 2026-08-22

### Changed

- Simplify product positioning and documentation navigation, split the CLI
  reference by task, and move historical release and security detail out of
  primary user paths without changing runtime behavior.
- Simplify the documentation homepage and navigation hierarchy, make stable
  release summaries self-contained, and align package discovery keywords with
  database testing and fixture generation.
- Refresh pinned setup-uv and CodeQL workflow actions while retaining exact
  commit pins and the existing release gates.

### Fixed

- Update the audited Hatchling build pin and frozen pip lock entry so package
  builds and dependency checks use the resolved non-vulnerable toolchain.

## [1.3.0] - 2026-08-21

### Added

- Profile one reviewed PostgreSQL or Trino `SELECT` as an aggregate-only source
  without returning query rows.
- Accept credential-free JDBC-style PostgreSQL and Trino endpoint configuration
  without requiring Java or a JDBC driver.
- Support bounded, qualified column wildcards for allowlisted database
  profiling.

### Changed

- Promote the publicly accepted RC1 database-source runtime to stable `1.3.0`
  without changing application behavior, public APIs, dependencies, workflows,
  containers, or security boundaries.

## [1.3.0rc1] - 2026-08-19

### Added

- Accept credential-free PostgreSQL and Trino JDBC-style endpoint URLs by
  normalizing them into the existing Python adapters without adding Java or a
  JDBC driver.
- Add disposable PostgreSQL and Trino JDBC launchers that reuse the existing
  synthetic, allowlisted, fixed-seed examples.
- Accept table-qualified PostgreSQL `schema.table.*` and Trino
  `catalog.schema.table.*` profile selectors, expanding bounded metadata into
  deterministic explicit-column snapshots before aggregate work.
- Add disposable PostgreSQL and Trino wildcard launchers that verify stable
  fields, deterministic generation, validation, and no copied source rows.
- Add `profile-query` for one reviewed local PostgreSQL or Trino `SELECT`,
  producing a virtual aggregate-only profile with a query fingerprint and no
  query rows.
- Add disposable PostgreSQL and Trino query-source launchers that run the
  profile, infer, deterministic generation, and validation pipeline.

### Changed

- Reconcile discovery, how-to, CLI/Python/configuration, safety, operations,
  examples, and support documentation for the database-source additions while
  distinguishing unreleased `main` from the published stable `1.2.0` package.

### Fixed

- Normalize psycopg scalar aliases such as `int8`, `float8`, and `bool` so the
  checked-in PostgreSQL query-source example accepts its supported live schema
  while unknown and composite output types still fail closed.

### Security

- Reject URL credentials, tokens, unsafe or unknown properties, malformed
  endpoints, unverified Trino TLS selection, non-allowlisted request defaults,
  and conflicting component configuration before database access, using fixed
  errors that do not echo endpoint values.
- Bound JDBC-style URL bytes and parsed host/database/catalog/schema components
  before client construction, using the same fixed non-reflective errors for
  oversized input.
- Reject unqualified, cross-scope, malformed, duplicate, empty, inconsistent,
  or over-budget wildcard metadata before aggregate profiling. Wildcards never
  authorize projection stars, source rows, preserve-as-is, category literals,
  provider/MCP disclosure, logs, or errors.
- Reject oversized, malformed, multi-statement, write, join, CTE, subquery,
  set, window, table-function, volatile-function, unqualified, unauthorized,
  or over-complex query sources before derived aggregate execution. Query
  text, literals, backend errors, endpoints, and result rows are never
  serialized or sent across provider/default-MCP boundaries.
- Record an AI-assisted independent review of the exact database-source
  runtime, with no unresolved Critical, High, or Medium SQL policy or
  source-to-sink privacy defect.

## [1.2.0] - 2026-08-15

### Added

- Publish checksum-covered Sigstore provenance for stable Python artifacts and
  verify it during release and post-publish acceptance.

### Changed

- Promote the accepted RC2 runtime, portable provenance, and security-boundary
  fixes to the stable `1.2.0` feature line without changing runtime behavior.

### Security

- Bound provider responses and nested JSON before application parsing, and
  replace rejected MCP argument details with fixed redacted errors.
- Reject malformed MCP messages before SDK dispatch so caller-controlled values
  cannot enter retained exceptions or local SDK validation logs.

## [1.2.0rc2] - 2026-08-15

### Fixed

- Stage the portable Sigstore bundle at its checksum-recorded `dist/` path
  before the post-publish workflow verifies `SHA256SUMS`.

## [1.2.0rc1] - 2026-08-15

### Security

- Publish portable, checksum-covered Sigstore build provenance with each
  GitHub Release and verify both Python distributions against the downloaded
  bundle during release creation and post-publish acceptance.
- Bound OpenAI advisor response text before application JSON/Pydantic parsing
  and reject oversized provider output with fixed redacted diagnostics.
- Reject excessive JSON dataset, profile/spec, and profile-cache nesting before
  application JSON/Pydantic materialization.
- Replace FastMCP/Pydantic argument-validation details with one fixed detached
  error before generator or Trino MCP can reflect a rejected caller value.
- Reject malformed typed MCP messages before SDK dispatch so caller-controlled
  values cannot enter local SDK validation logs or retained exceptions.

## [1.1.0] - 2026-08-12

### Added

- Add versioned JSON output for core CLI commands and generated completion for
  bash, zsh, fish, and PowerShell.
- Add an explicit opt-in GigaChat advisor through the official Python SDK.

### Changed

- Promote the accepted RC2 runtime and public CLI contracts to the stable
  `1.1.0` feature line without changing runtime behavior.
- Improve installed help, concise diagnostics, stable process exit codes, and
  optional-dependency guidance for interactive and automated use.

### Fixed

- Reject output format/suffix mismatches and prevent overwrite from replacing
  a different, incomplete, or mixed artifact bundle.

## [1.1.0rc2] - 2026-08-12

### Added

- Add one versioned `--json` success/error document for core CLI commands,
  structured local-only doctor states, and parser-derived completion for bash,
  zsh, fish, and PowerShell.
- Add stable process codes for missing dependencies or external services (`69`),
  unexpected internal errors (`70`), I/O failures (`74`), and cancellation
  (`130`) while retaining validation failure as `1` and usage/input failure as
  `2`.

### Changed

- Lead installed help with the bundled offline demo, remove checkout-only paths,
  show significant defaults, wrap command help at standard terminal widths,
  and reserve tracebacks for explicit `--debug` runs.

### Fixed

- Reject single-entity output format/suffix mismatches before generation and
  prevent `--overwrite` from replacing a different, incomplete, or mixed
  artifact bundle.
- Make optional MCP console scripts return concise, version-pinned installation
  guidance instead of a missing-dependency traceback.

## [1.1.0rc1] - 2026-08-12

### Added

- Add an explicit experimental GigaChat advisor through the official Python
  SDK, its optional `gigachat` extra, local-only doctor smoke, and the existing
  review-gated `agent-advise --provider gigachat` workflow.

### Fixed

- Replace only identity-matched GigaChat beta structured-output failures with
  the validated local baseline before repeating full proposal and core checks.

### Security

- Keep GigaChat on fixed verified-TLS endpoints with runtime-only mutually
  exclusive authentication, bounded requests and responses, strict structured
  output, redacted failures, and no source-row or exact preserved-literal
  egress.

## [1.0.0] - 2026-08-12

### Changed

- Promote the accepted RC6 runtime and public contracts to the first stable
  compatibility baseline without changing runtime behavior.

Detailed notes for `1.0.0rc1` through `1.0.0rc6` are retained in the
[pre-1.0 release candidate history](docs/release-history/pre-1.0.md).

## [0.12.0] - 2026-07-31

### Added

- Generated CLI parser-surface contract coverage for public commands, aliases,
  and agent workflow defaults ahead of the 0.12 interface refactor.
- A golden contract for the supported top-level Python export surface.
- Golden contracts for generation bundle filenames and validation reports.
- Golden contracts for generator and Trino MCP tool names and JSON schemas.
- A row-free semantic value provider contract with fail-closed validation for
  organization-specific synthetic values.

### Changed

- Expanded the supported CPython CI matrix from 3.11-3.12 to 3.11-3.14 and
  moved isolated wheel smoke tests to Python 3.14.
- Moved reusable argparse behavior, argument validators, recovery hints, and
  structured parser errors behind a dedicated CLI parsing boundary.
- Moved review-gated agent command registration behind the same parsing
  boundary without changing command names, options, defaults, or help.
- Moved dataset, validation, environment, audit, and examples command
  registration behind the CLI parsing boundary while preserving the public
  parser contract.
- Moved CLI error and validation-result rendering behind a dedicated
  presentation boundary without changing stdout, stderr, JSON, or exit-code
  behavior.
- Moved review-first agent human summaries and JSON document rendering behind
  the same presentation boundary while preserving output contracts.
- Moved examples, audit verification, and doctor output behind the
  presentation boundary, with typed doctor results separating checks from
  rendering.
- Separated generator MCP transport registration and audit wrapping from
  application services while preserving tool order and public contracts.
- Separated Trino MCP transport registration and audit wrapping from the
  allowlisted application services and opt-in safe SELECT policy.
- Added direct-service boundary tests proving unsafe workspace paths and Trino
  SQL are rejected before filesystem or database I/O.
- Documented the stable CLI, MCP transport, and application-safety boundaries
  in the implementation map and contributor workflow.

## [0.11.0] - 2026-07-31

### Added

- Guided provider-backed CLI flow with `agent-advise`, lazy optional OpenAI
  loading, structured proposal validation, and explicit review guidance before
  and after advice.
- Deterministic row-free golden fixtures for CLI JSON, MCP responses,
  `DatasetSpec`, advisor exchanges, and generation manifests, with an explicit
  review-first update command.

## [0.10.0] - 2026-07-30

### Added

- Optional OpenAI Responses API advisor with structured `AdvisorProposal`
  output, separate trusted and untrusted roles, bounded non-streaming requests,
  disabled response storage, provider-error redaction, reference-agent
  selection, and isolated dependency-budget coverage.
- Provider adapter guide covering the Python protocol, versioned JSON wire
  format, trust-channel mapping, implementation template, safety requirements,
  compatibility rules, and contract-test checklist.

### Changed

- Updated `docker/login-action` from 4.5.1 to 4.6.0 while retaining an
  immutable full-commit pin and matching workflow contract test.

## [0.9.0] - 2026-07-29

### Added

- Read-only `agent-status` inspection for planned and completed agent
  workspaces, with concise human output and a versioned `--json` contract.
- Automatic `agent-plan` source detection for CSV files, CSV folders, and
  validated safe-profile JSON, while retaining `--source-type` as an override.
- Metadata-only `agent-plan` review summaries covering inferred fields,
  sensitive classifications, relationships, confidence, assumptions, and
  safety warnings, with escaped untrusted names.
- Versioned `--json` results for `agent-plan` and `agent-approve`, plus
  structured machine-readable argument, input, and path errors across all
  three agent commands.
- Fingerprint-bound agent approval with random plan identifiers, profile and
  effective-spec SHA-256 values, read-only MCP plan inspection, and persisted
  `approval_receipt.json` records.
- Recoverable agent approvals with an atomic completion checkpoint,
  `recovery_required` status, CLI/Python/MCP recovery operations, full bounded
  bundle revalidation, and idempotent repeated approval.
- High-level generator MCP `plan_dataset` orchestration for workspace CSV
  files, CSV folders, and safe profiles, with automatic source detection and
  the existing review, approval, status, and recovery gates.
- Provider-neutral `DatasetAdvisor` request and proposal contracts with safe
  metadata-only input, fingerprint binding, strict proposal validation, and
  no provider SDK dependency or generation side effect.
- Recoverable `advise_agent_workspace` handoff with atomic
  `advisor_review.json` and `dataset_spec.yaml` persistence, conflict-safe
  retries, current-spec status summaries, and the existing approval gate.
- Provider-neutral `agent-advisor-request` and `agent-advisor-apply` JSON
  handoff for external model clients, with bounded proposal input, stale and
  conflicting content rejection, and no provider SDK dependency.
- Self-describing `AdvisorExchange` export with immutable trusted instructions,
  explicitly untrusted request metadata, and generated `AdvisorProposal` JSON
  Schema.
- Provider-neutral `ExchangeDatasetAdvisor` for application-owned
  structured-output clients, with defensive exchange copying and validation
  against the original fingerprint-bound request.
- Runnable review-first reference agent covering safe planning, advisor
  proposal persistence, read-only status, exact-fingerprint human approval,
  deterministic generation, and validation without a provider SDK.
- Read-only `agent-review` CLI and Python report with detailed field,
  relationship, privacy, and fingerprint metadata, bounded human output, and a
  versioned row-free JSON contract.

### Changed

- Updated the Docker build, registry login, and QEMU GitHub Actions to
  immutable Node.js 24-compatible releases.

## [0.8.1] - 2026-07-28

### Added

- Independent installation smoke tests for the base package and the Parquet,
  MCP, and Trino extras.
- Dependency-count and wheel-size budgets for release artifacts.
- Typed `AgentPlanSummary` and `AgentGenerationSummary` result models while
  retaining the existing serialized JSON and dict-style reads.

### Changed

- Aligned AI prompts and integration documentation with the review-first
  `DatasetSpec`, approval, output-format, and artifact-only MCP contracts.
- Extended strict type checking to the CLI and agent-facing interfaces.
- Documented `all` as a development, demo, and container convenience rather
  than the recommended installation.

## [0.8.0] - 2026-07-26

### Added

- Separate minimal OCI targets for the CLI, generator MCP server, and Trino MCP
  server, with non-root users and target-specific health checks.
- A hardened Compose deployment with read-only root filesystems, dropped
  capabilities, bounded resources, generator network isolation, narrow mounts,
  and Docker secret-backed audit logging.
- Tag-only multi-platform GHCR publication with BuildKit SBOM and provenance,
  GitHub artifact attestations, and keyless Cosign signatures.
- `TEST_DATA_AGENT_AUDIT_HMAC_KEY_FILE` as a bounded, no-follow alternative to
  placing an audit key directly in process environment.

### Security

- Container targets exclude dependencies and mounts outside their role: the
  generator has no Trino stack or network, and the Trino worker has no
  generator workspace.
- Base images and GitHub Actions are pinned to immutable digests or commit
  SHAs; pull-request jobs have no registry write permission.

## [0.7.1] - 2026-07-26

### Changed

- Running `test-data-agent` without a command now prints a guided start screen
  instead of failing with a missing-command parser error.
- `generate` reports the valid DatasetSpec and safe-profile forms when its
  input is missing or ambiguous.
- CLI argument and command errors now point to the exact contextual `--help`
  command for recovery.

### Added

- Added `test-data-agent examples` with copy-ready CSV, folder, DatasetSpec,
  safe-profile, agent-review, and validation workflows.
- Added `test-data-agent --version` and examples to command-specific help.
- Expanded the CLI reference and README discovery instructions.

## [0.7.0] - 2026-07-24

### Added

- Optional installation groups for Parquet, MCP, Trino, and the complete
  integration set.
- A documented, fail-closed DatasetSpec compatibility and deprecation policy
  with an explicit supported-version registry.
- Metadata-only MCP audit records authenticated with an HMAC-SHA256 hash
  chain, plus `audit-verify` integrity checks and bounded secure file handling.
- Review-first `plan_trino_dataset` and `approve_dataset_plan` MCP tools for
  turning safe Trino profiles into approved synthetic generation.

### Changed

- The base installation now requires only Faker, Pydantic, and PyYAML.
- `doctor` reports optional features without failing unless they are requested
  through `--require-extra`.
- Trino's generic `run_safe_select` MCP tool is disabled by default and
  requires the explicit `TRINO_ENABLE_SAFE_SELECT=true` opt-in.
- Inline MCP profile payloads are size-bounded before validation.

### Security

- Enabled audit deployments fail before MCP tool execution when the log path,
  key, permissions, link state, or size limit is unsafe.
- Audit events exclude tool arguments, SQL, profiles, rows, return values, and
  exception messages.
- Unknown DatasetSpec schema versions fail before generation or validation.

## [0.6.0] - 2026-07-24

### Breaking Changes

- `DatasetSpec` is now the only supported generation and validation contract.
  The deprecated `GenerationSpec` models, converters, generators,
  validators, CLI fallback, and package-root exports have been removed.
- `validate` now requires a generated dataset folder rather than a
  single-table row file.
- Single-CSV workflows now write the effective spec as `dataset_spec.json`
  instead of `generation_spec.json`.

### Changed

- Safe profile payloads with top-level `columns` remain supported, but they are
  normalized directly into `DatasetProfile` and then processed through the
  `DatasetSpec` pipeline.
- Removed specification files fail before generation or validation with a
  link to the `0.6.0` migration guide.
- The package version is now `0.6.0`.

### Removed

- Deleted the retired specification, row generator, row validator,
  compatibility adapters, compatibility package, and completed refactoring
  script.

### Fixed

- Tag releases now dispatch the dedicated PyPI workflow instead of invoking it
  as a reusable workflow, keeping GitHub's attestation Build Config URI aligned
  with the PyPI Trusted Publisher configuration.
- Post-publication installation now waits for the PyPI simple index to expose
  the new version after its JSON metadata and files become available.

### Security

- Release workflows now deny token permissions by default and isolate
  `contents: write` in the GitHub Release job, after build and attestation.
- Public PyPI verification now installs locked runtime dependencies and the
  exact published wheel with mandatory SHA-256 hashes.

### Documentation

- Replaced the monolithic README with a focused installation and quickstart
  entry point.
- Added task-oriented guides for first generation, multi-table datasets,
  artifact review, business rules, MCP setup, safety, configuration, and
  troubleshooting.
- Added a searchable MkDocs site with strict link validation and a dedicated
  documentation CI build.
- Added GitHub Pages deployment from `main` with least-privilege permissions
  and a post-deployment public availability check.
- Added a `0.6.0` migration guide, updated architecture and OpenSpec contracts,
  and reduced README to a concise project entry point with a prominent
  documentation link.

## [0.5.1] - 2026-07-24

### Added

- Tokenless PyPI publication through a dedicated GitHub OIDC workflow that
  publishes wheel and source distributions from an existing GitHub Release.
- Post-publication verification that compares PyPI SHA-256 digests with the
  GitHub Release distributions, installs the exact public-index package in an
  isolated environment, and runs its self-check.
- OpenSSF Scorecard analysis with results published to GitHub code scanning.
- Standard PyPI project links for documentation, issues, changelog, and release
  notes.

### Security

- PyPI publication uses a scoped `pypi` environment, job-level
  `id-token: write`, immutable action pins, published-release checks,
  tag-bound build-provenance verification, and independent distribution
  name/version validation before upload. Repository code does not execute in
  the OIDC-enabled publish job.
- Post-publication checks run without an OIDC token and fail if PyPI exposes
  missing, additional, yanked, renamed, or digest-mismatched distributions.

## [0.5.0] - 2026-07-24

### Added

- PEP 561 `py.typed` package metadata and strict mypy checks for the stable
  core, generation, and validation modules.
- Isolated installed-wheel smoke checks for package metadata, CLI entry
  points, and the `test-data-agent doctor` command.
- Pull-request dependency review that rejects newly introduced dependencies
  with known Moderate-or-higher vulnerabilities.
- Structured business-rule inputs for generator MCP generation and export,
  with workspace paths or bounded inline payloads.
- Business-rule fingerprints and compact validation summaries in generation
  manifests, with detailed bounded reports kept as workspace artifacts.

### Changed

- CI and the release gate now type-check the stable package core, and release
  publication verifies the built wheel before creating attestations.
- Business-rule models now reject unknown keys, dangling DatasetSpec
  references, unsafe sensitive literals, excessive input, and unsupported or
  overly complex formula syntax before generation.
- The package version is now `0.5.0`.

### Security

- CLI and MCP rule paths reject attempts to inject PII, credentials, tokens,
  or arbitrary string values through scenarios, enum rules, conditions, or
  formulas.
- Rule payload bytes, estimated row/rule evaluations, expression complexity,
  and detailed validation errors are bounded to prevent memory, CPU, disk, and
  model-context exhaustion.

## [0.4.0] - 2026-07-23

### Added

- Content-aware PII and credential detection for emails, phone numbers, SSNs,
  payment cards, JWTs, private keys, bearer tokens, known provider tokens, and
  high-entropy secrets, with a synthetic positive/negative regression corpus.
- Configurable limits for input files, rows, columns, cells, expanded Parquet
  data, YAML aliases/depth, generated artifact bytes, free-disk reserve, and
  wall-clock generation time.
- Live Trino integration tests against a digest-pinned official container.
- CodeQL SAST and full-history Gitleaks scanning with immutable action pins.
- Locked dependency resolution, hash-based vulnerability auditing, CycloneDX
  release SBOMs, SHA-256 checksums, GitHub build provenance, and SBOM
  attestations.
- Public disclosure and contribution guidance for AI-assisted development.

### Changed

- **Breaking:** the Trino MCP server now defaults to HTTPS and requires both
  catalog and schema allowlists. Intentionally unrestricted or plain-HTTP
  local environments must set the explicit override variables documented in
  README.
- Every Trino connection now applies validated server-side execution,
  run-time, and physical-scan budgets in addition to the client result-row cap.
- Dataset generation estimates output size before allocating rows and
  publishes review bundles only after validation and exact bundle-size checks.
- The build backend and GitHub Actions are version/SHA pinned; CI builds the
  project from the locked, non-editable environment.

### Security

- Sensitive values in neutral column names are masked or suppressed across CSV
  profiles, folder profiles, Trino profiles, masked samples, and imported
  profile JSON.
- CSV, JSON, YAML, and Parquet readers fail closed on oversized or deeply
  nested input; generated outputs reject symlinks and partial bundles are
  removed on quota, validation, or artifact failures.
- Trino SQL validation rejects work-expanding generic query shapes, likely PII
  projections, missing allowlists, insecure transport by default, and
  oversized client responses.

## [0.3.1] - 2026-07-21

### Added

- Agent Paranoid Android project naming, package metadata, and public
  attribution note for the Radiohead inspiration.
- Public release scaffolding: MIT license, security policy, contribution guide,
  GitHub issue and pull-request templates, Dependabot configuration, and
  publication checklist.
- Review-first agent orchestration with `agent-plan`, `agent-approve`, Python
  API models, documentation, and OpenSpec requirements.
- PlantUML architecture diagrams for the application overview, review-first
  agent workflow, and safety boundaries.
- MVP and release checklists, OpenSpec change templates, and golden-path CLI
  regression coverage for the README quickstart flow.
- Release smoke script, `test-data-agent doctor`, DatasetSpec JSON Schema, MCP
  examples, and release-process documentation.
- GitHub Actions quality gates for linting, compilation, tests, and an 85%
  coverage floor on Python 3.11 and 3.12.
- Hypothesis-based regression tests for SQL/PII and CSV safety boundaries.

## [0.3.0] - 2026-07-10

### Added

- A workspace-bounded generator MCP server with `profile_csv`,
  `infer_dataset_spec`, `generate_dataset`, `validate_dataset`, and
  `export_dataset` tools.
- Inline safe profile handoff from the Trino MCP workflow to DatasetSpec
  inference.
- Versioned `DatasetSpec` contract with `schema_version: "1.0"` and reference
  validation for entities, fields, relationships, constraints, and privacy
  rules.
- Synthetic generation manifests with seed, format, row counts, validation
  status, spec fingerprint, package/schema versions, and provenance flags.
- Runtime checks for unsafe sensitive profile distributions and exact source
  CSV row reuse.
- A safe Trino-profile to synthetic CSV demo and end-to-end coverage.

### Changed

- Synthetic emails now use `example.test`; phone and SSN-like values use
  explicitly reserved or invalid test ranges.
- DatasetSpec JSON artifacts are emitted as JSON when the output suffix is
  `.json`; YAML remains the default for `.yaml` and `.yml`.
- Legacy Trino profile JSON containing both `source_type` and `columns` is now
  routed correctly instead of being accepted as an empty DatasetProfile.

### Fixed

- Safe Trino SELECT validation now rejects CTEs, joins, subqueries, ordering,
  table functions, and likely PII hidden behind aliases.
- Generation size limits apply to direct and legacy generator APIs, not only
  CLI workflows.
- DatasetSpec business rules, primary-key uniqueness, relationship cardinality,
  typed conditional defaults, and aggregate count mappings are validated.
- CSV safety checks use detected encoding and delimiter; duplicate headers are
  rejected and Parquet preserves homogeneous scalar types.
- Generation bundles and profile caches use collision checks, atomic writes,
  and cache keys that include rule-sampling configuration.

## [0.2.0] - 2026-07-10

### Added

- Domain-agnostic `DatasetProfile` and `DatasetSpec` pipeline.
- Multi-entity deterministic generation, relationship reconciliation,
  constraint solving, and validation.
- Safe CSV-folder profiling, profile caching, and CSV/JSON/Parquet export.
- Compatibility adapters and deprecation warnings for legacy
  `GenerationSpec` workflows.

[Unreleased]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.7.0rc1...HEAD
[1.7.0rc1]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.6.0...v1.7.0rc1
[1.5.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.5.0rc1...v1.5.0
[1.5.0rc1]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.4.0...v1.5.0rc1
[1.4.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.3.2...v1.4.0
[1.3.2]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.3.2rc2...v1.3.2
[1.3.2rc2]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.3.2rc1...v1.3.2rc2
[1.3.2rc1]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.3.1...v1.3.2rc1
[1.3.1]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.3.1rc2...v1.3.1
[1.3.1rc2]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.3.1rc1...v1.3.1rc2
[1.3.1rc1]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.3.0...v1.3.1rc1
[1.3.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.3.0rc1...v1.3.0
[1.3.0rc1]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.2.0...v1.3.0rc1
[1.2.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.2.0rc2...v1.2.0
[1.2.0rc2]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.2.0rc1...v1.2.0rc2
[1.2.0rc1]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.1.0...v1.2.0rc1
[1.1.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.1.0rc2...v1.1.0
[1.1.0rc2]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.1.0rc1...v1.1.0rc2
[1.1.0rc1]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.0.0...v1.1.0rc1
[1.0.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.0.0rc6...v1.0.0
[1.0.0rc6]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.0.0rc5...v1.0.0rc6
[1.0.0rc5]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.0.0rc4...v1.0.0rc5
[1.0.0rc4]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.0.0rc3...v1.0.0rc4
[1.0.0rc3]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.0.0rc2...v1.0.0rc3
[1.0.0rc2]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.0.0rc1...v1.0.0rc2
[1.0.0rc1]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.12.0...v1.0.0rc1
[0.12.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.11.0...v0.12.0
[0.11.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.9.0...v0.10.0
[0.9.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.8.1...v0.9.0
[0.8.1]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.8.0...v0.8.1
[0.8.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.7.1...v0.8.0
[0.7.1]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.7.0...v0.7.1
[0.7.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.5.1...v0.6.0
[0.5.1]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.3.1...v0.4.0
[0.3.1]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/wa-pis/agent-paranoid-android/releases/tag/v0.2.0

[1.7.0]: https://github.com/wa-pis/agent-paranoid-android/compare/v1.6.0...v1.7.0
