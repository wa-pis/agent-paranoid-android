# File profiling guide

Read this guide for CSV, Parquet, folder profiling, profile caches, samples, or
schema inference.

Treat every input file as potentially sensitive. Profiling may retain only
metadata and bounded evidence needed to build a generation specification.

Apply shared safety and inference policy to every source adapter. `source_type`
is provenance, not permission to expose evidence. Typed profile JSON, legacy
JSON and custom source labels must not bypass the same safety gates. Missing
evidence stays unknown; do not fetch source rows to make adapters look alike.

| Source | Evidence available to the policy |
| --- | --- |
| CSV file, folder, byte snapshot and row-digest routes | Streamed field values, bounded distributions and complete distinct counts |
| Parquet | Schema/file metadata and native Arrow types only; no row-group reads or content-detection claim |
| PostgreSQL / Trino tables | Existing authorized aggregates and bounded category evidence |
| PostgreSQL / Trino query sources | No-row schema, existing aggregates and projection provenance; no query result rows |
| Legacy profile JSON | Supplied metadata/counts and bounded top-value evidence |
| Typed profile / spec JSON | Shared typed safety gates and explicit reviewed metadata |

SQL query-source files follow the same rule. Parse and authorize the bounded
file before database access, retain only a source fingerprint, policy version,
virtual schema, and safe aggregates, and never retain SQL text, literals,
backend messages, endpoints, or query rows. Database wildcard selectors must
first resolve to a deterministic explicit-column snapshot.

## Allowed evidence

The DuckDB distinct backend sets its private scratch directory while opening an
empty connection, with extension loading and Python replacements disabled.
It then disables external access before registering the digest stream or
executing any query. Passing scratch and external-access settings together to
the constructor is unsafe for portability because native option order varies.
Failure to disable access must close the connection without consuming digests.

- column names and inferred data types;
- null ratios and approximate distinct counts;
- bounded values and counts for explicitly allowlisted non-sensitive business
  enums, or frequency-ranked synthetic labels for other categorical fields;
- numeric ranges and percentiles;
- date/time ranges;
- string-length distributions;
- masked patterns; and
- synthetic examples that were not copied from the input.

Keep representation, semantic inference and sensitivity separate for every
source. Single-file and folder CSV profiling resolve semantics from counters
over every nonempty value in the existing pass. Content candidates must account
for at least 80% of those values; compare integer counts to avoid rounding at
the boundary. Conflicting evidence or insufficient support yields no semantic
type. Known credential formats, private-key markers, explicit Bearer values and
secret assignments retain strong semantic priority even when rare. Any sensitive
signal still marks the field sensitive and suppresses exact extrema, percentiles
and raw categories.

Retain the reason for a signal separately from its conservative privacy type.
Bare or partially hyphenated SSN-shaped digits need compatible SSN or `tax_id`
context; a two-hyphen SSN format supplies structured evidence at the column
threshold without proving an assigned identity. Luhn matches need card, `cc` or
PAN word context. Entropy and JWT shapes need credential context such as secret,
token, password, credential or an explicit supported key phrase. Generic key,
identifier and hash names do not provide it. These weak signals stay sensitive
when their semantics are unknown; use generic length masks instead of claiming
SSN or secret semantics from uncorroborated evidence.

Database and legacy aggregate-profile adapters apply the same signal-strength
policy to existing top-value counts. Threshold inference needs strictly valid
integer counts and a known strict-integer full non-null population at least as
large as the observed count sum. Compare weighted support against that full
population, including values absent from the bounded top-value list. Unknown
or malformed coverage supports only strong-credential semantic priority; any
recognized sensitive signal still requires protection even with invalid count
metadata. Preserve explicit saved semantic metadata and continue content checks.
Reuse existing aggregate evidence without new queries, samples or row access.
Forward existing exact non-null counts, including PostgreSQL and query-source
counts; never reconstruct exact coverage from rounded null ratios.

Screen accepted source scalar categories and existing numeric extrema with the
shared bounded canonical/retained-float checks, including native numeric values.
String input guards also retain strict raw-string protection. Recognized risk
suppresses exact summaries and raw categories even when semantics is unknown;
extrema alone do not establish whole-column semantic support. Typed profiles
reject exact sensitive numeric summaries for every source label. Legacy
normalization keeps safe numeric shape, masks or synthetic identifiers instead.
The strict generated-row value API and explicit reviewed `DatasetSpec` numeric
scaling retain their separate existing contracts.

Split name hints into words across separators and camel case. Numeric role
words such as `count`, `amount` and `rate` prevent names like `email_count` from
forcing contact semantics. Numeric spelling alone is weak phone evidence;
require a compatible explicit phone hint before assigning that semantic to an
otherwise numeric column. Name/address hints may be used for nonnumeric fields
without sensitive content matches. The resolved semantic/type/sensitivity
decision must be invariant under row permutations. Existing bounded samples,
category ordering and reservoir statistics do not promise byte-identical full
profiles under those permutations.
Conservative name risk also recognizes complete words `cc`, `pan`, `passwd` and
the phrases `tax_id`, `api_key`, `access_key` and `private_key` across supported
separators and camel case. Preserve every prior positive sensitivity decision.

Counters contain fixed signal categories and counts, retain no additional raw
values and are not serialized. Keep conservative name-based sensitivity, raw
content detectors, strict generation privacy, masking and local-category guards
independent of semantic inference. Numeric representation or an unknown semantic
type never authorizes disclosure or local preservation.

Single-file and folder CSV profiling share the existing bounded numeric-content
checks, including original/canonical and retained-float representations. Carry
the detected signal reason through those representations. Keep
the narrow negative non-integral decimal exception; do not broaden it to positive
dotted values or integral identifiers. Inspect all values, including late outliers.
Strict generation and masking classifiers retain their original conservative
type results, priority and exception behavior. Evaluate semantic precision and
recall on an independently labeled synthetic corpus with hard negatives;
measure privacy protection separately, since a sensitive opaque identifier can
correctly have unknown semantics. Corpus metrics do not establish general
real-world recognition accuracy.

Completed file, snapshot, row-digest and folder CSV profiles label
`unique_ratio_kind` as `exact` (ratios rounded to six decimal places), without
the former distinct-value ceilings. Older single-CSV payloads default the
additive field to `unspecified`. Small profiles track normalized non-null
SHA-256 fingerprints in Python sets. In the unreleased implementation, a file
profile or folder entity whose sets together exceed the shared default of
1,000,000 distinct fingerprints switches to streaming DuckDB. This is a handoff threshold
across columns, not a row limit or a separate uniqueness ceiling. Large inputs
with low cardinality can remain on sets.

The handoff drains the accumulated fingerprints and continues the same CSV
iterator. It never reopens the source, repeats type or sensitivity inference, or
changes bounded samples, category order, identifier pools, relationships, or
constraints. Both paths must produce the same complete profile and fingerprint.
Distinct-count backend selection does not change the profile cache format.
The `profiling` extra supplies DuckDB and PyArrow; without it, crossing the
threshold fails with installation guidance instead of silently growing the sets.
Until a new release is published, install this extra from the development
checkout as described in [Installation](../getting-started/installation.md#unreleased-large-folder-profiling).

Only integer field ordinals and HMAC-SHA256 tokens enter DuckDB. A fresh 32-byte
key remains in memory for one counting invocation; neither the key, original
values, column names nor unkeyed SHA-256 fingerprints enter spill files.
DuckDB runs one fixed exact-distinct query over lazy Arrow batches of at most
50,000 tokens, in an in-memory database with a private temporary directory
(`0700` on POSIX). External access, extension loading/installation, Python
replacement scans and logging are disabled; configuration is locked before
the query. A 128 MiB buffer limit, 2 GiB spill limit, one query thread and one
asynchronous I/O thread are explicit. The buffer limit is not a process RSS cap.

Existing input-byte, row, cell, sample and deadline budgets still apply. The
native query deadline uses the remaining profiling budget. Close the reader and
connection and remove scratch before returning counts; backend or cleanup
failures must be value-free and prevent partial trusted profile/cache
publication. Abrupt process termination may leave keyed scratch behind; there
is no secure-erasure or hard total-memory guarantee. Fingerprints and keyed
tokens never appear in profile artifacts, caches or responses.

Legacy profiles may retain `lower_bound`; display “at least X%”, not exact
uniqueness. Such evidence cannot nominate a primary key or define a fixed
identifier pool. The historical single-CSV 99,999 boundary remains censored for
older non-exact metadata; new exact counts are not constrained by it. Relationship discovery
still excludes lower-bound parent keys and omits lower-bound child distinct ratios
from numeric evidence. Older profiles and other producers may use `unspecified`,
not proven exact; reprofile old CSV artifacts to obtain complete counts. This
statistic is unrelated to the planned percentage of unchanged values after
transformation. Current cache format 9 invalidates older folder caches and
recomputes signal-strength semantics, numeric types, counts and repeated-identifier pool
sizes. Existing saved profiles and plans are not rewritten; reprofile to obtain
the corrected metadata.
Unspecified metadata is omitted from canonical profile fingerprints to preserve
saved-plan compatibility; explicit exact/lower-bound evidence remains hash-bound.

## Forbidden behavior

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

All source profiles feed the same specification-based generation, privacy and
validation code. Explicit eligible CSV streaming APIs can use a spec inferred
from any source; this does not opt source-profile, review/approval or MCP routes
into streaming or broaden their permissions.
