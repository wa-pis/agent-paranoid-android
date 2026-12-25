# File profiling guide

Read this guide for CSV, Parquet, folder profiling, profile caches, samples, or
schema inference.

Treat every input file as potentially sensitive. Profiling may retain only
metadata and bounded evidence needed to build a generation specification.

CSV floating-point parsing accepts finite results only. NaN, infinity and
overflowing exponent text do not form a valid numeric distribution. Reprofile
affected files; do not treat a previous nonfinite statistic as numeric evidence.
Positive numeric text can still be phone-like or sensitive. A numeric majority
does not suppress a late phone, card or secret. Reviewed `numeric_measure` is
a generation-spec contract, not authorization to declassify a CSV profile.

Parquet profiles represent unavailable null and distinctness statistics as
`null`, not zero. Unknown distinctness cannot nominate a primary key or supply
relationship-confidence evidence.
Automatic spec inference rejects unknown null ratios; provide an explicit
reviewed spec rather than silently inventing a distribution. Local sensitivity
inspection uses bounded batches with existing cell, expanded-byte and time
budgets. It retains only flags, not values; composite content is conservatively
sensitive. Exhaustion fails without publishing a partial trusted profile.
Numeric inspection uses an explicit textual representation only for sensitivity,
not field matching. Unsupported binary evidence is conservatively sensitive.
The existing local profiling deadline spans inspection and metadata finalization;
the generation deadline is not a substitute.

SQL query-source files follow the same rule. Parse and authorize the bounded
file before database access, retain only a source fingerprint, policy version,
virtual schema, and safe aggregates, and never retain SQL text, literals,
backend messages, endpoints, or query rows. Database wildcard selectors must
first resolve to a deterministic explicit-column snapshot.

Stable 1.8.1 uses query-source policy `1.2`.
Sensitivity follows projected source-column names through aliases, so renaming
a protected column cannot authorize exact categories or temporal bounds. The
existing query language, grouped-aggregate restrictions, batched summaries,
allowlists and database work budgets remain unchanged. Policy fingerprints
change; reprofile query sources before a new review.

## Inferred specification publication

MCP `infer_dataset_spec` captures the original invocation budget before loading
inline or saved profiles and forwards it through artifact inference, JSON/YAML
serialization and atomic publication. Phase checkpoints reject expired work
before the next phase. Calls to the artifact inference workflow without a budget
create one bounded invocation budget; direct spec-writer calls retain their
optional budget and existing overwrite default. MCP publication refuses a
concurrently created destination.

The standalone CLI carries its explicit `--overwrite` choice through CSV and
folder profiling, database profile publication, inferred JSON/YAML specs and
relationship reports. No-overwrite publication preserves a competing destination
even at final installation. The existing direct Python profile helpers retain
their replacement default; CLI permission is passed explicitly. This does not
change source access, profile contents, deadlines or MCP publication policy.

The CSV profile artifact writer and the inferred-spec artifact workflow's
profile precheck also check their original deadlines during profile safety
traversal. An expired classifier result stops the scan before the next
candidate. Artifact inference forwards the same budget into the planner's
profile safety scan and its conditional safety check of the built specification
when reviewed overrides or inference options apply. The checkpoints do not
charge rule-work units. General planner traversal keeps its existing phase
boundaries. MCP uses that same deadline in both existing safety scans of
completed profiles and while normalizing legacy JSON `columns` metadata for
inference. Publication rollback remains limited to the captured output
identity.
A response failure after a successful atomic commit retains the completed
artifact; it does not authorize deleting a concurrent replacement.

## Shared semantic and privacy evidence

Column semantics use counters over the complete available population, with
word-based name context including separators, camel case and acronyms. At
least 80% of non-null values must support one semantic type. Aggregate top
lists use their original counts against an exact full-column non-null count;
a short top list is not normalized into artificial certainty. Missing or
inconsistent coverage leaves semantics unknown, except that any recognized
strong credential format still yields `secret`.

Formatted SSNs and contextual credentials remain strong recognition signals.
Digit-only SSNs, Luhn matches, JWT shapes and high-entropy strings retain
`sensitive` but require matching name context for semantic inference. Numeric
phone-shaped values require phone context; a measure name such as `quantity`
does not become a phone merely because its digits match that shape. An unknown
semantic type never clears sensitivity or permits exact source values.
Changing row order does not change these counters or the inferred semantics.

The shared scalar and name policy also guards legacy/JSON profiles, PostgreSQL,
authorized query sources, Trino and Parquet. Use each source's existing evidence:
schema-only or insufficient aggregate evidence stays unknown, with no added row
reads or broader SQL. Explicit saved semantics remain metadata, subject to
privacy checks. Sensitive numeric extrema are suppressed independently of the
source label, and exact local-category checks inspect native integer content.
Parquet keeps its existing bounded inspection and conservative composite/binary
handling; it does not gain speculative semantic inference.

## Allowed evidence

- column names and inferred data types;
- null ratios and approximate distinct counts;
- bounded values and counts for explicitly allowlisted non-sensitive business
  enums, or frequency-ranked synthetic labels for other categorical fields;
- numeric ranges and percentiles;
- date/time ranges;
- string-length distributions;
- masked patterns; and
- synthetic examples that were not copied from the input.

Parquet `decimal128(p,s)` and declared PostgreSQL/allowed-query
`numeric(p,s)` retain schema-only precision and scale (up to 38 digits) in
`DatasetProfile`; no decimal source values or extrema are retained. A profile
cannot supply exact generation bounds on its own: infer-spec requires a human
to provide a reviewed `decimal_range` in DatasetSpec 1.1 or an explicit
`infer-spec --decimal-fields` mapping. Coarse numeric profiles may include
`zero_ratio`, `subunit_ratio` and `min_subunit_magnitude`; these are aggregate
prevalence and orders, never exact decimal bounds. Higher declared
precision fails closed. Unbounded SQL `numeric` retains its legacy approximate
FLOAT path and must not be presented as exact financial evidence.

Single-file and folder CSV profiles now retain exact non-null distinct counts
over normalized values, using private SHA-256 digests rather than source text.
Small profiles use Python sets. When the sum of retained per-column digest-set
entries exceeds 1,000,000 within a CSV file, counting hands the existing sets
and the remaining iterator to a streaming DuckDB/Arrow backend. This is an
entry threshold across columns, not a row limit; the input is not reread.
The former CSV distinct-count censor no longer stops counting at 10,000 values.

DuckDB and Arrow are an optional `profiling` extra in stable 1.8.1.
For stable 1.8.2 preparation, check [publication status](../1.8.2-release-status.md) and wait for verified publication before using:

```bash
python -m pip install "agent-paranoid-android[profiling]==1.8.2"
```

The published 1.7.1 package does not contain this extra. Small CSV
profiles need neither dependency. Crossing the threshold without them fails
with installation guidance instead of returning a truncated trusted count.

The backend receives ephemeral keyed digests in batches of 50,000, never raw
source values. Its private scratch directory is removed after success or
failure; cleanup failures reject the profile. External access, replacement
scans, extension installation/loading and logging are disabled. DuckDB uses
one thread, a 128 MiB engine memory limit, a 2 GiB temporary-storage limit and
the existing profiling deadline. These controls do not bound total process
RSS, Arrow allocations or the initial Python sets. Other input/file/cell and
sampling limits still apply.

`unique_ratio_kind="exact"` identifies complete CSV distinct evidence. Folder
CSV ratios use non-null normalized values and round to six decimal places;
single-file CSV normalization retains its released distinct/total-row ratio.
The exact marker describes complete distinct-count evidence. Existing
`lower_bound` evidence, including bounded Parquet counts, must still display
“at least X%”; its ratio is truncated downward. It cannot nominate a primary
key or exact identifier pool. Relationship discovery excludes lower-bound
parent keys and omits lower-bound child ratios from numeric evidence. Older
profiles and other producers retain `unspecified` rather than being silently
promoted to exact. This statistic is unrelated to the planned percentage of
unchanged values after transformation.

Computed folder CSV numeric summaries use the same content-sensitive policy as
other source adapters; protected summaries mark the field sensitive and are
omitted before publication or caching.
CSV INTEGER quantiles use exact interpolation with one ties-to-even rounding;
constant FLOAT endpoints remain unchanged rather than acquiring rounding noise.
Cache format 12 invalidates older folder caches and recomputes their evidence,
including shared semantic/privacy counters, finite numeric statistics,
numeric-storage proof and repeated-identifier pool sizes. Caches contain no
distinct digests, DuckDB state, raw rows or sensitive source values.
Unspecified metadata is omitted from canonical profile fingerprints to preserve
saved-plan compatibility; explicit exact/lower-bound evidence remains hash-bound.

## Forbidden behavior

These are source-free profiling/generation rules. The separate gated selective
transformation contract (ADR-0029) permits explicit mapped replacements to equal
other source values for every field, with value-free sensitivity notes. It does
not permit raw profile/review/transport disclosure or broaden direct preserve.

- copying or shuffling source rows;
- exposing real names, emails, phones, addresses, IDs, tokens, secrets, or
  other PII;
- preserving unique sensitive identifiers;
- leaking rare free-text values; or
- using a source sample as generated output.

Profile implementations should detect delimiter, encoding, and headers where
practical; infer types; estimate nulls and cardinality; detect likely PII;
mask sensitive evidence; and produce a reusable profile suitable for spec
inference.

Local category preservation is requested with a typed, field-scoped
`entity.field` allowlist. CLI workflows accept repeatable
`--local-category ENTITY.FIELD` options and persist the reviewed scopes in the
safe profile and inferred DatasetSpec. The allowlist is authorization input,
not proof that a value is safe; content checks remain mandatory before any
source literal is preserved. Database entities use their complete qualified
identity, for example `--local-category hr.public.employees.status`.

Bound file size, rows, cells, sample size, and wall-clock work. A cache may
store metadata-only profiles, source fingerprints, and explicitly allowlisted
bounded non-sensitive enum values, but never raw rows or sensitive source
values. Infer local relationships and conditional rules before replacing
non-allowlisted categorical values, then rewrite their predicates to the same
synthetic labels so generation semantics remain intact. On deadline
or budget failure, do not publish a partial profile as trusted evidence.
The registered reviewed common transformation workflow checks configured session total-byte
ceilings before profile capture. Existing behavior policies are parsed before
source capture so each source's file-byte ceiling is checked before reading and
while reading. New policy drafts use the configured session/default file ceiling;
aggregate limits remain independent, with no truncation or automatic increase.
Single-CSV generation binds its complete-row reuse check to non-reversible row
digests collected during the same CSV read that produced the profile; it does
not reopen the mutable source path before publication.
Review-first agent plans also bind CSV and CSV-folder approval to a SHA-256
digest of the source bytes captured before profiling. Approval and final
publication fail closed if those bytes change, and older unbound plans must be
replanned.
Dataset folders require one artifact stem per entity across CSV, JSON, and
Parquet inputs; duplicate stems fail before any row artifact is read.
The local profiling deadline is checked between individual field operations
and field finalization steps, not only between rows and files.

The normal flow is:

1. profile the input;
2. infer a generation specification;
3. generate synthetic data;
4. validate it; and
5. export the result.

Folder numeric sensitivity inspects both exact canonical decimal and retained float representations. Cache reuse binds the sorted local-category field authorization and verifies it against the stored profile; changed permissions require fresh profiling.

Exact local categories inspect integer values as decimal text for sensitive content, while retaining permitted small integers and booleans in their original types. Rejections do not include source values.

Dataset validation reads Parquet in256-row batches. Actual batch bytes and retained Arrow dictionary logical expansion share the configured `TEST_DATA_AGENT_MAX_PARQUET_EXPANDED_BYTES` allowance across Parquet entities; metadata page sizes are only an early gate. Rows and scalar leaf cells are cumulative across CSV, JSON and Parquet. Nested Parquet values obey cell/depth limits, and string character/binary byte lengths are checked before batch conversion to Python rows. Dictionary accounting includes retained storage plus logical expansion and is conservative. Arrow must decode one batch before these checks: native decoder peak RSS, page/dictionary allocations and Python object overhead are not bounded by this payload allowance. No partial dataset is returned on rejection.

Single-file CSV profiling carries an explicit budget through preflight, row/cell inspection and column finalization. Its default local deadline uses `TEST_DATA_AGENT_MAX_LOCAL_PROFILE_SECONDS`; an inherited MCP request deadline is checked at the same checkpoints. Profile serialization, temporary-file flush/fsync and post-replacement directory fsync are covered. Expiry restores an existing output through a same-directory rollback link, or removes a newly published output; temporary files/links are cleaned and a typed invocation-limit failure is returned. Concurrent replacement fails without overwriting the other writer. CSV row-digest profiling and generation retain the inherited request deadline through staged single-entity publication; expiry during replacements uses the existing rollback path. Checks are cooperative boundaries, not preemption of an active parser or filesystem operation.

Parquet profiling shares the dataset reader's Arrow leaf, depth, and size
checks and cumulative cell and decoded-byte limits before Python conversion.
Bounded composites remain conservatively sensitive. The profiler uses one
local budget and any captured MCP request deadline through footer size checks,
null-statistics checks, and payload reads. It disables Arrow prebuffering,
selects one row group at a time, and checks before each advance of the
256-row iterator and after it returns, including on exhaustion. The profiler
discards a late batch without inspecting it and returns no partial profile.
These checks cannot interrupt a native operation already running or bound OS
read-ahead or native decoder peak RSS.

CLI `profile-parquet` carries the same local deadline from preflight through
the completed profile's safety checks, JSON serialization, and file sync.
If it expires during atomic publication, the CLI removes its newly installed
profile or restores the previous one when the output still belongs to that
publication. `--overwrite` is required at commit as well as preflight.
On success the CLI reports the profile summary without reopening the file.

Folder formula, temporal, conditional, aggregate and relationship mining share one cumulative inference-evaluation allowance, using `TEST_DATA_AGENT_MAX_BUSINESS_RULE_EVALUATIONS` (default5,000,000). Candidate work and row comparisons are charged inside loops. Existing local and captured MCP deadlines are checked there; exhaustion returns no trusted profile/cache. Public mining helpers accept an optional explicit `LocalProfileBudget` and preserve their normal candidate ordering and confidence semantics.

Transformation CSV output rejects formula-capable string cells and headers
before publication instead of modifying exact replacement text. Valid numeric
scalars retain numeric output, including negative values. Typed Parquet/SQL
output is governed by its own scalar encoding contract.

CSV-folder inventory uses streaming directory enumeration, checks the local and
captured invocation deadlines for every entry (including non-CSV entries),
rejects the first matching file beyond the configured file count, and sorts
only the bounded inventory. Cache fingerprints and agent fingerprints use the
same inventory control. Dataset validation applies it to CSV/JSON/Parquet.
Source byte fingerprinting charges actual per-file and aggregate bytes while
reading, with deadline checks before and after each bounded read. Growing
inputs fail closed; static inputs retain the existing fingerprint framing.
These are cooperative checks and do not preempt an active filesystem operation.

Cache fingerprint/load/write helpers accept an optional keyword-only
`LocalProfileBudget`; folder profiling passes its existing budget through cache
inventory. Default CLI/MCP source detection also uses bounded enumeration.

Transformation profile and policy files are captured below the trusted default
or explicit session total-byte ceiling before YAML parsing. A larger run budget
cannot raise this bootstrap file limit. After bounded parsing, explicit saved
profile limits may raise the aggregate source budget; session limits still win.

Saving a captured batch profile bounds every external recapture to its original
admitted byte length. Growing sources or declarations are rejected before payload
allocation; exact byte comparison still rejects other mutations before publication.

Common transformation CLI and MCP preserve the fixed cleanup-incomplete warning
when publication rollback cannot confirm removal. Inspect the selected destination
before retrying; private failure details remain suppressed.

CSV rows wider than their header are rejected with a value-free input-limit
error before retention or profiling. Missing fields retain existing null padding.
This structural check does not establish a native CSV parser peak-memory bound.

CSV folder relationship inference uses matching descriptive identifier names
and field types. Numeric overlap alone is insufficient. Generic id/key/uuid
and ambiguous parent domains require explicit reviewed relationships. Cache
format 12 invalidates older inferred bindings; reprofile saved artifacts.


Parquet distinctness reuses the scalar sensitivity scan and retains at most
10,000 private SHA-256 scalar digests per column. Complete supported equality
reports exact non-null distinctness; overflow reports lower_bound. Binary,
composite and nonfinite numeric values stay unknown. Do not serialize digests
or nominate primary keys/pools from this evidence. Invalid or absent metadata
null counts remain unknown independently. A row-count mismatch rejects the
profile; existing decoded-byte/cell/deadline limits remain in force.


Local-category validation must reject invalid fields/positive-integer limits
before iteration and stop upon the first candidate beyond the configured cap.
Never materialize an arbitrary iterable before cardinality validation. Query
category scope/type checks follow no-row schema inspection but precede row-count
and column aggregates. Keep the default 20-value preservation policy; recovery
omits the opt-in rather than silently truncating or raising a global limit.

CSV `numeric_storage_type` is complete finite storage evidence for a phone-like
column, not a declassification or precision claim. Keep source sensitivity and
masked distributions. Only an independently authored `numeric_measure`
`decimal_range` supplied through `infer-spec --decimal-fields` may replace an
eligible CSV measure in the generation spec. Protected names, identifiers and
key/relationship bindings veto replacement. Unknown semantics alone cannot
authorize replacement: the profile must retain complete finite phone-only
numeric-storage evidence and a physical integer/float type. Weak SSN/card/secret
signals, even in a late row, invalidate that proof. Cache format 12 invalidates older
folder evidence; changed profile/spec fingerprints require fresh review.

Folder cache identity includes the source directory and file identities and change
timestamps as well as the category authorization and rule sample size.

Review-first CSV profiling binds the bytes consumed by the parser to the
source digest. Approval checks the same digest while scanning for complete-row
reuse and rechecks it before publication. The digest framing is unchanged.
