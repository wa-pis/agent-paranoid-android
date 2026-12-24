# Generation, validation, and business-rules guide

All sources and output adapters share the [source/output contract](../reference/source-output-matrix.md).
Implement and test source/format additions through the same reviewed DatasetSpec
and deterministic rule engine.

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

Reviewed DatasetSpec `1.1` can generate exact `decimal_range` fields with
precision at most 38 and explicit base-ten bounds. This source-free path uses
integer units and exports Parquet `decimal128`, never binary FLOAT. Automatic profiling still does not infer exact source bounds. Ordinary DECIMAL
formulas and aggregate mappings use bounded rational arithmetic, with one
ROUND_HALF_UP rounding at the target scale and precision overflow rejection.
Sensitive DECIMAL ranges remain disallowed.
Row and aggregate formula constants, numeric bounds and condition range endpoints retain literal
privacy checks before assignment or comparison, including schema-less rule-file
calls. Sensitive names, semantics and flags veto typed literal targets even when
optional validation reports are disabled. Only reviewed DECIMAL `numeric_measure`
fields retain their existing scoped numeric-literal exception.
Quoted field references in aggregate calls remain metadata rather than literal values.
Decimal validation and CSV, JSON, Parquet and SQL serialization share a
fixed-point text bound of 41 characters, covering sign, leading zero, decimal
point and 38 fractional digits. Non-finite values and excessive expansion fail
before formatting, including controlled-invalid Parquet fallback cells. This
does not relax declared precision, scale or range checks.
Recognizable phone/card-like DECIMAL bounds and final values fail closed even
when optional validation reporting is disabled. Do not treat a declared numeric
type as permission to bypass content checks. Explicit reviewed `numeric_measure`
DECIMAL fields may use the bounded policy described in
[RC4 feedback disposition](../rc4-external-feedback.md); sensitive names, flags,
identifiers and privacy classification veto it. Profiles never assign it automatically.

After constraint solving, valid-mode generation also performs unconditional
schema/type and recognizable-PII checks before returning rows to any export or
publication adapter. These safety checks are not disabled by validation-report
settings. Controlled negative generation may violate schema rules by design,
but it must still pass the privacy check.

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
String identifiers retain the exact `synthetic_` plus ASCII integer namespace,
including when their field has email, phone or SSN semantics. Identifier generation
takes precedence over semantic formatting. Privacy validation recognizes only that
exact token on identifier fields, not arbitrary prefixed sensitive text; ordinary
non-identifier sensitive fields still use their semantic synthetic formats.
The optional distribution `prefix` is retained legacy metadata and does not
change this namespace or insert source text into generated identifiers.
Fewer output rows or nulls can leave some pool members unused. Source frequencies
are not reproduced, and declared relationship constraints still take precedence.
Repeated-key pools are not nominated as primary keys; an explicit primary key
cannot have a pool smaller than its requested row count.
Legacy lower-bound and censored CSV counts cannot infer a fixed pool. New CSV
profiles continue exact distinct counting through the optional bounded DuckDB
handoff described in the [profiling guide](profiling.md).
Other aggregate profiles may supply approximate counts: these define the requested
synthetic pool, not proof of exact source cardinality. Reprofile older artifacts
to obtain pool metadata; no source-preservation permission is implied.

Batch transformation relationship validation distinguishes logical null from
empty text: only `None` is null, and empty strings participate in scalar foreign
key membership and one-to-one cardinality. The shared relationship validator
keeps its legacy generated-CSV default unless a caller explicitly selects
`empty_string_is_null=False`.

Ordinary formula evaluation enforces fixed per-operation resource caps independently of wall-clock checks: strings and bytes are limited to1,000,000elements; integers and Fraction components to16,384bits; Decimal coefficients, absolute exponents and arithmetic context precision to1,024. Sequence concatenation/repetition checks the prospective size before invoking the operator, including named operands and intermediate results. Built-in numeric arithmetic and bounded string/byte operations remain supported; list/tuple/bytearray and overloaded objects are not formula operands. Rejections contain no operand values. These caps complement dataset/output budgets rather than replacing them.

Common YAML loading rejects recursive aliases before construction. Expanded alias nodes share `TEST_DATA_AGENT_MAX_INPUT_CELLS`; expanded scalar bytes share `TEST_DATA_AGENT_MAX_INPUT_FILE_BYTES`. Ordinary bounded acyclic aliases remain supported. Physical alias/depth ceilings still apply, and errors contain no input values. These checks precede model construction and JSON serialization.

Every `generate_dataset` consumer performs the common output allocation estimate before Faker setup and row creation, including direct Python calls, PostgreSQL SQL export and transformation synthesis. Filesystem capacity checks remain in I/O workflows. String construction checks `TEST_DATA_AGENT_MAX_INPUT_CELL_CHARS` before random-character allocation. These conservative payload estimates and cooperative deadlines do not promise an exact peak-RSS ceiling.


Deterministic native constraints and business rules share an explicit
`GenerationBudget` through generation, solving, business application and
validation, including mandatory writer reconciliation before publication.
Writers and the PostgreSQL SQL renderer accept the caller's keyword-only
`budget`; standalone writer calls
create a bounded allowance when none is supplied. An adapter must not restart
the invocation allowance or deadline at the export boundary.
Transformation synthesis also passes that original budget into final projection
validation, across generation-policy references and inputs sharing a batch.
Final validation charges the remaining rule-work allowance and checks the
original cooperative deadline; an outer check after return cannot replace this
delegation. Previously uncharged final work can now exhaust a tight allowance.
Deadline admission and publication checks also apply without business rules or
optional validation reports, including stdout, Parquet and PostgreSQL SQL export.
Schema validation uses that same invocation deadline in dataset reports,
mandatory generated-data checks and batch final validation. It checks entry,
completion, entity/field preparation, rows, primary keys and cells, including
missing/malformed input and nullable-cell paths. Use `budget.check` here;
schema work does not consume native/business-rule evaluation units. The internal
schema helper creates a bounded default only when its budget is omitted. This
scope does not promise deadline checks inside every normalization/privacy loop.
Generated-row privacy validation shares the original deadline at its three
callers: dataset reports, mandatory generated-data checks and PostgreSQL SQL
rendering. Entry/completion, field-policy preparation, entities, rows, cells and
early failure returns check time without charging native/business-rule work.
Mixed/negative modes and disabled optional reports retain this enforcement.
An expired detector call cannot return a privacy result or rows after the next
checkpoint; outer execution/publication boundaries retain sanitized limit errors.
Internal calls without a budget receive one bounded default. Privacy decisions,
including numeric-text, identifier and DECIMAL exceptions, are unchanged with
sufficient time. Normalization and spec/profile safety loops remain separate.
Dataset normalization separately shares the caller budget at both report and
combined generated-validation call sites, including ordinary writer/streaming
validation and SQL rendering. Check entry/completion, schema entity/field
preparation and supplied entity/row/cell traversal, including continuation and
structural-error paths; check after parsing before copying or assigning a row.
No native/business-rule work is charged or reset. With sufficient time, parsing,
ordered errors, input identity, copy-on-write behavior, text/DECIMAL and caller
immutability stay unchanged. Internal omitted budgets get one bounded default.
The direct mandatory generation validator and transformation synthesis do not
use this helper. Spec/profile scans and hard CPU/RSS preemption remain separate.

The ordinary dataset reader applies the existing local input deadline to
Parquet opening, footer checks, batch iteration (including exhaustion),
inspection and conversion. For MCP validation of a non-scalable synthetic
bundle, it also honors the original request deadline. A late read fails
before validation receives the dataset, so neither interface writes a report.
Timely behavior and cumulative input limits stay the same. These checks are
separate from the validation engine and scalable bundle reader.

Ordinary CSV validation applies that same input deadline during encoding
and header admission, row reads including end of file, and scalar conversion.
The reader checks any captured MCP deadline first. A late read returns no
partial dataset or report; on-time CSV parsing and limits are unchanged.

Ordinary JSON validation checks the same deadline around bounded text reads
and parsing, during the depth scan, and while inspecting nested row values.
The reader checks any captured MCP deadline first. It rejects late input
before returning a dataset, without changing the existing row and cell
limits or the handling of on-time JSON metadata.

Scalable Parquet revalidation uses the execution-policy deadline while
opening the file, checking its schema, advancing Arrow batches and
converting rows. The captured MCP request deadline still takes precedence.
Checks at native boundaries reject late batches or exhaustion before
validation can publish a report. Successful reports, the policy batch
size and resource limits are unchanged. Manifest verification and
validation report publication retain their separate contracts.

For scalable `validate --output`, the local artifact helper uses the same
execution-policy budget for dataset validation and report publication. The
JSON writer rejects late serialization and checks the deadline during atomic
publication. Its existing rollback removes an expired new report or restores
the previous report when it still owns the installed artifact. Timely report
bytes and overwrite behavior are unchanged. MCP publication retains the
captured request deadline.

For ordinary `validate --output`, the invocation budget created after input
reading also covers report destination preflight, JSON serialization and
atomic publication. Elapsed validation time remains part of that budget.
Late publication uses the writer's existing identity-aware rollback to remove
the new report or restore the previous report after an authorized overwrite.
Timely report bytes and CLI results are unchanged. The bounded input reader
keeps its separate local deadline.

Both ordinary and scalable `validate --output` pass the caller's explicit
`--overwrite` choice through destination preflight and atomic publication.
Without it, a report created by another writer during serialization or at
final installation is preserved and the call fails with the existing
sanitized path error. Explicit overwrite retains the existing replacement
and deadline rollback behavior. MCP uses its separate no-overwrite writer.

Local validation report admission also protects the explicit specification,
external business rules and every existing top-level bundle entry from report
replacement, including resolved-path and hardlink aliases, even with overwrite.
Bundle comparisons stream under the original report deadline. New ordinary
in-folder reports and independent external report overwrite remain supported.
No-output validation and MCP's separate publication policy keep their scope.

Dataset specification safety scans on budgeted generation preflight, mandatory
post-solve validation, validation reports, PostgreSQL rendering, scalable
admission, tiled generation and streaming CSV share the original generation
deadline. The local scalable bundle workflow passes the same finite policy
budget from early admission to writer admission, so elapsed time is carried
forward. A standalone scalable writer still starts its own policy budget.
Check before traversing another entity, field, classification rule,
category, masked pattern or exact DECIMAL candidate, and after detector work
before accepting the result. These checks do not consume rule units. Mandatory
scans still run when optional privacy reporting is disabled. Unbudgeted direct
spec checks and profile safety keep their existing scope; the checkpoints do not
interrupt a classifier or guarantee hard CPU/RSS bounds.
Native/business-rule row, field, expression and relationship-graph loops check
the cooperative deadline and charge cumulative work against
`TEST_DATA_AGENT_MAX_BUSINESS_RULE_EVALUATIONS`. Direct Python entry points also
create a bounded budget when none is supplied. Native rule amplification is
estimated before row generation; business rule preflight uses actual supplied
row counts. Mixed/negative FK and aggregate estimates conservatively include
repeated parent/table scans for every possible selected row, even with a small
invalid ratio. Budget failures escape formula error reporting and abort the
workflow before trusted publication. Optional validation report settings do not
disable mandatory post-solve rule checks. Explicit keyword-only budget support
in business callbacks is optional; existing two/three-argument callbacks remain
supported. These operation allowances are conservative cooperative controls,
not CPU-instruction or peak-RSS guarantees.

Generation seeds are bounded before generator setup: persisted DatasetSpec seeds
remain nonnegative and at most 2**63-1; direct Python generation also permits
signed 64-bit negative seeds for compatibility. Oversized seeds fail closed
without truncation or hashing, bounding synthetic identifier width.

Business validation failure details contain rule location and condition only;
conditional allowed-values failures never embed the rejected cell value.


Temporal sampling must compute whole-second offsets with integer timedelta days
and seconds. Float total_seconds can round long fractional spans upward and
violate a reviewed maximum. Preserve the existing second-resolution policy;
calendar grain is unknown unless a separate reviewed typed contract is active.

A partial temporal bound that reverses the interval after applying the existing
2020/2025 defaults must reject with a value-free explicit-bounds hint. Do not
silently clamp it to a date outside the supplied interval.


FormulaRule accepts optional typed `when` using the existing Condition policy.
False branches skip both assignment and expression validation, with explicit
eligible/evaluated/skipped counters. Omitted predicates preserve old hashes and
report shape. Predicate fields cannot be row-rule write targets; conditional
assignments sharing a target require proven disjoint equality/membership sets.
Schema-less calls enforce predicate literal privacy too. Keep the expression
AST unchanged and predicate work on the same GenerationBudget. EAV examples
remain independently authored models, never source-row pivots.

Explicit DatasetSpec relational_scenarios bind exact synthetic orphan quotas and
optional generated-parent ordinal fan-out to effective counts. Preparation lives
in rules/relational_scenarios.py; generation allocates a bounded key preview and
validation independently reconciles final counts. Controlled invalid references
remain invalid even when expectations match. Scenario specs require mandatory
schema/privacy/native/business/scenario reconciliation at generation and writer
boundaries, regardless of optional reporting settings. Omitted declarations
serialize as absent. See the relational synthesis contract for conflicts/limits.

<a id="180rc1-candidate-generation-and-csv-optimizations"></a>

## 1.8.0 generation and CSV optimizations

Stable 1.8.1 provides an explicit `tiled-v1` process API and
`generate --stream-csv [--workers 1..4]`. These coexist with ordinary generation
and the released `scalable-v1`/`scalable-relational-v1` execution policies; no
engine is selected automatically by row count. See
[parallel generation and streaming CSV](../how-to/parallel-generation.md) for
the exact public options, bounds and seeded compatibility.

The public streaming option admits one nonempty entity in valid mode, without
relationships, native constraints, embedded business rules or relational
scenarios. Callback rules, source-folder reuse checks and other unsupported
specifications retain the ordinary path and its ordinary limits. A reviewed
execution policy cannot be combined with this separate option. The pure
Python CSV path does not require Arrow or DuckDB.

Each tile passes the same schema/type, normalization, native and privacy
checks; global row counts and declared primary-key uniqueness are checked
before publication. The manifest records `tiled-v1`, and ordinary bundles
retain their existing algorithm identity. Fixed tile seeds make tiled output
independent of the worker count, but do not reproduce the ordinary or scalable
engine's random stream. Whole-row distinctness is not promised without a
suitable declared key. Primary-key tracking still grows with output size;
bounded tiles are not a fixed peak-memory guarantee.

Eligible ordinary CSV export combines mandatory checks and report construction
over one normalized view rather than repeating equivalent full passes. Schema
checks prepare field policy once per invocation. Normalization copies only
rows requiring conversion, does not mutate caller input, and preserves string
field contents and exact DECIMAL text. These changes retain optional report
settings and the unconditional schema/privacy gates. Typed CSV continues to
use `backslash-null-v1`, including null/empty distinction, reversible formula
protection and exact bounded fixed-point DECIMAL encoding. Final output uses
the existing private staging, byte/disk limits and atomic bundle publication.

Integer comparisons, sums and integral aggregate results preserve exact
integers beyond binary FLOAT precision; nonfinite approximate values are not
numeric evidence. Native formulas, aggregate mappings, temporal repairs and
conditional-required repairs execute in a shared dependency order, so readers
see finalized inputs. Duplicate calculated targets and cycles reject before
publication. Existing expression/literal privacy rules, DECIMAL arithmetic,
constraint validation and cumulative operation/deadline budgets still apply.
