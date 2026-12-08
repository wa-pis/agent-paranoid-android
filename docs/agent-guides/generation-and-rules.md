# Generation, validation, and business-rules guide

Read this guide for generation models, validators, foreign keys, formulas,
scenarios, invalid cases, or cross-table behavior.

Represent business logic as structured YAML or JSON and give it executable
semantics. The LLM may draft or infer a rule, but deterministic code must
enforce and validate it.

Supported rule categories include:

- field and row rules;
- cross-table and foreign-key rules;
- conditional and temporal-ordering rules;
- formula and aggregate-formula rules; and
- scenario-distribution rules.

The generator must:

- produce records satisfying requested rules;
- preserve referential integrity when requested;
- generate invalid records only when explicitly requested;
- label or report controlled invalid cases;
- validate every rule after generation; and
- produce a business-validation report.

After constraint solving, valid-mode generation also performs unconditional
schema/type and recognizable-PII checks before returning rows to any export or
publication adapter. These safety checks are not disabled by validation-report
settings. Controlled negative generation may violate schema rules by design,
but it must still pass the privacy check.

Row privacy validation prepares field sensitivity and metadata once per entity
and call. Rebuild this plan on every invocation so specification edits are
observed. Reject composite values before skipping actual non-string scalars;
all nonempty strings retain the existing content classifier and synthetic
namespace checks. Declared numeric types must not bypass strict raw-string
privacy. This preparation must not cache row decisions or change detector policy.

The shared content classifier skips secret-assignment regex searches only when
both `:` and `=` are absent, and email regex matches only when `@` is absent.
These are necessary characters in the original expressions. Preserve those
expressions, flags, Unicode behavior, detector priority and entropy arithmetic;
do not add value caching or synthetic-prefix shortcuts. The same decisions also
serve profiling, masking, category, provider and rule checks. Strict raw-string
privacy and report-only numeric decoding remain separate policies.
Profiling may use fixed signal reasons to distinguish weak semantic evidence
from strong credential formats. That distinction must not relax these strict
type results or generated-row privacy: a weak or unknown semantic still retains
the existing sensitive-content decision.

Ordinary generation and schema validation prepare typed field distributions once per
entity and call. Keep this preparation local to the call so specification edits
are observed on the next invocation. Preserve the existing random-call order,
seeded results and all privacy, type, relationship and constraint checks.
The tiled generator prepares distributions once per logical tile.

Field generation selects only the distribution relevant to the reached scalar
branch. Preserve categorical precedence and null/invalid/identifier/sensitive/
provider priority, including exact Random/Faker state transitions and errors.
This optimization must not add metadata/value caching or source-specific policy.

Schema validation also prepares scalar type checkers and primary-key metadata
once per entity and invocation. Preserve existing scalar parsing, mapping rows,
field/count/required/length/type/key checks and diagnostic order. Rebuild from
the effective specification on every call; do not cache row verdicts or introduce
source-specific shortcuts. Privacy and other mandatory checks retain their
existing boundaries.

Value normalization checks row structure and scalar eligibility before avoiding
string-parser metadata work for actual non-string values. Preserve declared
numeric/boolean decoding, nullable empty strings, ordered errors and copy-on-write
identities; never mutate caller rows. Keep any prepared conversion metadata local
to one call, observe later specification edits and retain raw-string privacy as
a separate check. The shared policy applies to every source-derived spec.

The opt-in [parallel Python API](../how-to/parallel-generation.md) uses a separate
`tiled-v1` seed namespace with fixed 4,096-row logical tiles. Keep process I/O in
its adapter and deterministic row generation in `generation/tiled_generator.py`.
It preserves results across worker counts and runs global solving/validation
in the coordinator; its seeded values differ from the ordinary legacy API.
CLI/MCP approval and source-row overlap workflows are not integrated with this
row-returning API.
Its private tile visitor returns candidates: any streaming consumer must run
mandatory checks before Arrow conversion, database staging or file writes.
The benchmark-only streaming comparison supports one valid-mode entity without
relationships/constraints and adds exact whole-run primary-key/count checks;
it does not replace global validation for general specifications.

The public CSV bundle exporter accepts an explicit streaming policy, and the
spec-only CLI route accepts `--stream-csv`. Eligible single-entity valid-mode
specifications without relationships, constraints or a business-rule applier
use `io/streaming_csv.py`: mandatory checks run before writing, global key/count
checks cover the whole entity, and existing atomic bundle publication owns the
specification, report and manifest. The existing reproducibility engine field
records `tiled-v1`. Other specifications retain the legacy generator and limits;
streaming-specific bounds must not raise fallback budgets. Source-profile,
review/approval and MCP routes do not opt in. CSV uses the standard library;
this path must not import optional Arrow or DuckDB modules.

CSV encoding changes must preserve exact header and cell bytes, including
formula neutralization, scalar formatting, column order, quoting and record
endings. Retain schema handling and errors, input non-mutation, bounded streaming
tiles, output/time checks and atomic file/bundle publication. Formatting applies
to all source-derived specifications; encoding never replaces validation or
privacy checks and must not cache row decisions across calls.

Valid-mode CSV bundles without a business-rule applier share mandatory checks
and report evaluation before writing. The spec-only CLI omits its known default
no-op rule wrapper for ordinary and streaming generation; custom callbacks and
rule files keep their mutation boundary. A private candidate generator is confined
to that checked workflow; the public `generate_dataset` API still enforces its
mandatory checks before returning rows. Streaming shares checks within each tile
and reuses normalized values for global keys. Keep strict privacy classification
of raw generated values separate from report decoding of declared numeric strings.
Reports retain section settings, order and fail-fast behavior, and rows are not
changed. Do not cache validation across calls or mutations. Callback workflows,
other formats and non-valid modes retain their existing validation order;
post-callback mandatory checks remain necessary even when report sections are off.

Formula and aggregate calculations use a shared dependency order; cycles and
conflicting calculation targets fail before generation. Temporal and conditional
rules still do not form a general constraint solver. Revalidation decodes CSV
scalars by declared field type without mutating input rows and preserves integer
comparison and sum/count precision.

Important rules must be represented by typed models and executable validators,
not only by free-form LLM reasoning. Keep generation deterministic with an
explicit local seeded random source. Do not introduce source-row reuse,
identity preservation, or implicit real-value dictionaries as a shortcut.
Entity names reserved for generated control artifacts are rejected by the
dataset specification and writer before any output file is created.

Review-first plans warn when date/time ranges lack endpoints: default generation
uses 2020-01-01 for a missing minimum and 2025-01-01 for a missing maximum.
These are fallback assumptions, not observed source bounds or measured fidelity.
Set explicit bounds in the reviewed specification when a particular period is
required. This warning does not change generation or certify source-period utility.

Repeated identifier fields inferred from CSV profiles use a fixed synthetic key
pool: four distinct source keys yield four synthetic keys even when output grows.
Only the count is carried forward, never source identifiers or row mappings.
The typed `synthetic_identifier` distribution accepts positive integer `pool_size`;
without it, identifiers retain their existing per-row generation behavior.
Pools cycle deterministically and unrelated identifier domains remain disjoint.
Fewer output rows or nulls can leave some pool members unused. Source frequencies
are not reproduced, and declared relationship constraints still take precedence.
Repeated-key pools are not nominated as primary keys; an explicit primary key
cannot have a pool smaller than its requested row count.
Lower-bound counts and historical censored single-CSV profiles cannot infer a
fixed pool. New complete single-file and folder counts are exact.
Other aggregate profiles may supply approximate counts: these define the requested
synthetic pool, not proof of exact source cardinality. Reprofile older artifacts
to obtain pool metadata; no source-preservation permission is implied.
