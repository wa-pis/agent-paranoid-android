# CLI Command Index

English · [Русский](../ru/reference/cli.md)

This reference describes stable `1.8.2`, with explicitly marked `1.9.0rc1`
additions. The candidate is published; check its
[status](../1.9.0rc1-release-status.md) before installing it. Check
[publication status](../1.8.2-release-status.md) before installing. For complete tasks start with
[the user guide](../index.md) or [Transform Local Data](../how-to/transformation.md).
Historical anchors are retained so existing links keep working.

Generation retains supported intentionally invalid output and its validation
report, but returns exit `1` / JSON status `validation_failed` when validation
fails, including `mixed` and `negative` modes. Spec, profile and CSV inputs use
the same contract. Valid reports return exit `0`. Privacy failures still prevent
publication; invalid mode never bypasses them.

The executable is `test-data-agent`. Built-in help is the authoritative option
reference for the installed version:

```bash
test-data-agent
test-data-agent --help
test-data-agent COMMAND --help
test-data-agent --version
```

Running without a command prints the available commands and safe starting
points, then exits successfully.

Use these focused references for task detail:

- [CLI Workflows](cli-workflows.md)
- [CLI Automation And JSON](cli-automation.md)
- [CLI Errors And Exit Codes](cli-errors.md)
- [Shell Completion](shell-completion.md)

Stable 1.8.2 standalone profile, inference, relationship-report and PostgreSQL
SQL-export commands carry `--overwrite` through atomic
publication. Without it, a competing destination created after preflight is
preserved, including at final installation. Explicit overwrite retains existing
replacement behavior. This does not grant permission to replace input artifacts.

Stable 1.8.2 `validate --output` rejects a destination
that aliases its specification, external business rules or an existing top-level
bundle entry, including hardlinks, even with `--overwrite`. Choose a distinct
report path. An unrelated external report can still be replaced explicitly;
a new report inside an ordinary bundle remains supported. Existing report
deadlines and atomic publication checks still apply.

## Generate And Validate

| Command | Purpose | Primary output |
| --- | --- | --- |
| `demo` | Run the offline fictional example | Synthetic CSV bundle |
| `profile-csv` | Profile one CSV into safe metadata | Profile JSON |
| `profile-parquet` | Profile one Parquet file into safe metadata | Profile JSON |
| `profile-example` | Profile a folder with one CSV per entity | Profile JSON |
| `infer-spec` | Infer a reviewable `DatasetSpec` | YAML or JSON spec |
| `generate-from-csv` | Run the complete single-table workflow | Data file and review artifacts |
| `generate-from-example` | Run the complete related-table workflow | Dataset bundle |
| `generate` | Generate from a spec or safe profile | Data file or dataset bundle |
| `validate` | Validate generated data against a `DatasetSpec` | Validation report |

Stable 1.8.2 includes [`estimate-capacity`](../how-to/dataset-capacity.md), which
forecasts file/database bytes and optionally local generation time. The same
guide describes opt-in `scalable-v1` policy settings and their existing bounds
and calibration limits.

Stable 1.8.2 additionally provides explicit
`generate --stream-csv [--workers 1..4]` and `doctor --require-extra profiling`.
These new options are absent from published 1.7.1; check
[release status](../1.8.2-release-status.md) and see
[Parallel Generation And Streaming CSV](../how-to/parallel-generation.md) for
eligibility, fallback, limits and the separate deterministic `tiled-v1` stream.

<a id="import-json-schema-local-unreleased"></a>

### Import JSON Schema (1.9.0rc1)

`1.9.0rc1` adds `import-json-schema`. The published stable `1.8.2` package does
not provide this command. The candidate is published; check the
[candidate status](../1.9.0rc1-release-status.md) before installing it.
It reads schema metadata and saves a reviewable `DatasetSpec` JSON candidate:

```bash
test-data-agent import-json-schema schema.json \
  --entity widgets --count 100 --seed 7 --output dataset_spec.json
```

The local input path and all four options are required. `--count` must be
positive and `--seed` non-negative, within existing generation limits. Choose a
fresh `.json` destination: existing files are refused, including input aliases.
Symlinks and non-regular input/output paths are refused. There is no
`--overwrite`, stdin/stdout document mode or automatic generation.

The schema must declare `$schema` exactly as
`https://json-schema.org/draft/2020-12/schema`, `type: object` and
`additionalProperties: false`. Every property must be required and non-nullable.
The supported flat, single-entity subset is:

- `boolean`, using an explicit synthetic 50/50 assumption;
- `integer` with inclusive `minimum` and `maximum` between -1,000,000 and
  1,000,000; the candidate includes matching validation rules;
- `string` with explicit `minLength` and `maxLength` between 1 and 256.

Optional fields, null/type unions, `number`, nested objects/arrays, references,
URI resolution, enums, constants, defaults, examples, annotations and every
other unsupported keyword are rejected. Admitted constraints are translated
through existing DatasetSpec generation and normalization rules. Existing
privacy checks can also reject a schema.

This translates generation constraints; it does not add strict validation of raw
JSON Schema instances. Later DatasetSpec validation accepts `0`/`1` and boolean
text such as `"true"` for boolean fields, and integer text such as `"3"` for
integer fields; an integral float such as `3.0` may be refused. Import summaries
for candidates with boolean or integer fields report the fixed
`datasetspec_scalar_coercion` assumption; string-only summaries omit it. Default
valid generation produces correctly typed rows within the imported bounds and
lengths. Null and empty strings remain invalid for every admitted non-nullable field.

Input limits are 256 KiB, depth 8, 4,096 decoded nodes and 128 properties.
Entity/property names use `[A-Za-z_][A-Za-z0-9_]*` and at most 64 ASCII
characters; numeric tokens use at most 64 ASCII bytes. Stricter configured
limits and one deadline apply through saving the candidate.

Import makes no database, network or provider calls and creates no rows.
Global `--json` returns the existing success envelope with counts, fixed
assumptions, `review_required: true` and the selected artifact path. Human,
JSON and `--debug` failure output use safe errors without schema contents.
Review the saved candidate and its synthetic assumptions before using the
separate [`generate` workflow](cli-workflows.md#reviewed-datasetspec).
Saving it does not approve a dataset or establish source distributions.

## Selective Transformation (Review And Policy Decisions)

`transform-review SOURCE POLICY.yaml` reads a fixed local source snapshot and
the policy's referenced local mapping files, then prints value-free field
decisions and a snapshot digest. It does not approve, transform, or export
source rows. Mapping paths in the policy are relative to the policy file's
directory. Use `--table NAME` when the entity name differs from the source
filename stem; `--json` wraps the same review in the standard CLI response.
The policy's `input_format` selects CSV, Parquet or an already captured
PostgreSQL/Trino query-result envelope. Configured query capture is a separate `transform-batch query-execute`
operation; this review command neither imports SQL scripts as data nor connects
to a database.
Installed fictional acceptance covers all four inputs and three outputs
using the same saved policy and review digest, including public command execution.
Native Parquet/captured-result input supports nullable strings, signed integers,
float64, BOOLEAN, date32 and declared decimal128. Native Arrow timestamps,
nested types and unsupported numeric shapes fail closed; this is not a promise
of arbitrary Parquet input support. Textual DATETIME output conversion is separate.
For exact-text plans, a single-file policy may declare a top-level
`file_text_mapping` and optional CSV `mapping` on each `replace_text` field.
The review reports configured scopes but never shows mapping literals;
matching field rules take priority over file-wide rules, without cascading.
Duplicate keys within either table are rejected. Review itself never produces
replacement output; execution consumes the separately reviewed snapshot.

CSV review uses literal empty cells: an empty cell is a non-null string. A
behavior policy may set `csv_nulls.input_token` to a nonempty explicit null
marker; the marker is matched exactly and excluded from type inference. The
executor additionally uses `csv_nulls.output_token` for null output.
Setting a marker is not approval or execution. Source/output markers are
separate from a mapping file's `null_token`. All settings are bound to the
exact policy snapshot, so changing them invalidates existing approvals.
The schema fingerprint must match this transformation-specific profile;
ordinary source-free profiling still treats empty cells as missing values.
Single-source review requires an existing valid policy. The separate
`transform-batch create --create-csv-policies` workflow can prepare common-profile
CSV policy proposals; it does not approve their decisions. Review never silently
repairs a stale fingerprint or approves the revised policy.

Add `--trace` to the same read-only command for up to 50 row/column/rule
ordinal events plus match counts. It reads only the fixed snapshot (at most
10,000 replacement cells), returns no source or replacement literals or
value hashes, and fails closed above the limit. Unmatched cells are counted,
not copied. This is debugging metadata, not a preview of output or approval.

Review alone does not authorize source preservation. The separate local
approval and execution entrances below enforce the exact reviewed snapshot.

<a id="implemented-rc-execution-candidate"></a>

### Transformation Execution

The registered implementation uses the same saved policy and reviewed
`snapshot_sha256` for `transform-execute SOURCE POLICY DESTINATION
--snapshot-sha256 SHA`. Output format comes from the policy; destination must
be a new bundle, never an existing directory or an input file. Success reports
digest, provenance counts and output-budget metadata, not rows. The consumer
uses `transformation_completed` inside the existing JSON `result` envelope;
errors retain the existing `error` envelope and exit code.

The development correction for runtime-flag routing preserves accepted
unambiguous abbreviations of `--json` and `--debug`. Invalid arguments for
`transform-execute`, `transform-approve` and `transform-batch` retain the fixed
transformation diagnostic without reflecting rejected values; requesting JSON
retains one versioned error document on stdout, no human stderr and exit code 2.
Arguments after `--` keep their literal meaning, ambiguous abbreviations remain
errors, and `transform-batch` operation arguments pass through unchanged. This
parser correction adds no approval or execution authority.

Preservation additionally requires a matching restricted local receipt.
Explicit `substitute` and `replace_text` use one contract for all fields:
mapped values may equal other source values, including sensitive permutations.
Review retains a value-free sensitivity note. Such values stay only in the
selected local mixed-origin output, never CLI summaries or logs. This does not
authorize direct preservation or a copying fallback.

Only `transform-approve SOURCE POLICY RECEIPT --snapshot-sha256 SHA` in a
controlling terminal may create one after displaying the value-free review
and receiving fresh `APPROVE`. Piped input, flags and agent approval cannot
replace this confirmation. `--json` keeps the review/prompt visible on the
terminal. Execution consumes that receipt with `--receipt RECEIPT`; changing
source, policy, classification or referenced mapping/generation-policy bytes
requires review and approval again. Sensitive, unknown or conflicting fields
remain ineligible for preservation.

Run caps are `--max-total-input-bytes` and `--max-output-bytes`.
They may lower, not silently raise, effective session/profile limits. A request
above the ceiling and actual exhaustion are distinct typed failures with safe
counters and supported recovery keys. Cleanup-incomplete errors require local
inspection of destination/staging before retry; they do not permit overwrite.
Database capture and private `derive` are not enabled by this entrance.

These commands are available in stable `1.6.0`.
The finite fictional transformation/session campaign completed for stable;
see the [current evidence and limits](../release-evidence-1.6.0.md).
Command discovery, fictional tests and release acceptance do not authorize a
dataset. Changed activation still requires its safety/spec and exact-source
review gates; ordinary generation stays source-free.

The existing decision wizard feeds this same
execution contract: edit an already reviewable policy with `transform-review
SOURCE POLICY --decide --edit-actions`, save with `SAVE`, then review the saved
bytes again and use that digest for execution. Inline and local CSV substitution
mappings follow the same workflow; CSV paths remain relative to the policy.
Saving decisions does not issue a preservation receipt. If the saved policy
retains any eligible source field, separate local `transform-approve` remains
mandatory before CLI or MCP execution. The wizard does not create or repair an
invalid initial policy or turn a sensitivity answer into approval.

<a id="closed-common-profile-workflow-candidate"></a>

<a id="common-profile-workflow-16-rc"></a>

### Common profile workflow

Stable `1.6.0` provides `transform-batch` in the CLI and
`common_transformation` in the running generator MCP server. Their operations are:

| Operation | Required local arguments | Effect |
| --- | --- | --- |
| `create` | root, draft profile, configuration destination | Save policies/spec/references only; optional `--decide` invokes the local wizard. |
| `review` | root, saved profile | Return a bounded value-free plan and exact digest. |
| `approve` | root, saved profile, new receipt, `--snapshot-sha256` | Require fresh controlling-TTY confirmation; pipe/flag approval is rejected. |
| `validate` | root, saved profile, `--snapshot-sha256` | Validate temporary output without retained publication. |
| `execute` | root, saved profile, `--snapshot-sha256` | Execute temporarily, or retain a new direct-child bundle with `--destination`. |
| `query-execute` | root, saved profile, configured query references, new destination | Capture once, review and complete the separate [configured SQL workflow](#configured-sql-sessions-16-rc). |

All operations require explicit `--max-total-input-bytes` and `--max-review-bytes`;
review/validate/execute/query-execute also require `--max-output-bytes`.
Saved-profile `validate`/`execute` need `--receipt` when preserving values;
`query-execute` obtains any required receipt locally within its owning session.
Creation from absent CSV policies requires
`--create-csv-policies --seed INTEGER`; initial proposals are unknown/drop-only,
not approved decisions. `--edit-actions`/`--edit-formats` require `--decide`, and
CSV creation with interactive decisions requires explicit action editing.
Saving configuration changes reference paths and requires a fresh reviewed digest.
Existing files, unsafe references and output destinations are not overwritten.
Registration is not authorization to process a dataset. The finite fictional
stable campaign completed with [recorded limits](../release-evidence-1.6.0.md);
it does not issue preservation authority or clear changed activation.

Stable `1.6.0` exposes these operations under `transform-batch`. Its
machine-readable success and error responses use CLI schema version `1.0`;
success metadata is inside `result`, not flattened into the envelope. Runtime
`--json`/`--debug` flags are accepted before the command, before the operation,
or after operation arguments. Debug does not disclose rejected arguments.
Controlling-TTY approval remains local-only; `create` and `SAVE` never issue a
receipt. Isolated CLI/MCP checks alone do not approve changed public activation.

Save the profile and field decisions, review the
exact saved inputs, then validate against the returned digest. Obtain local
approval only when the selected actions preserve values, and execute using that
same digest and receipt. Editing an input, policy, mapping or output setting
requires a fresh review; a receipt is not a reusable blanket approval. Agents
can consume a matching receipt but cannot issue one.

For these workflows install the recommended stable `1.8.2` release.
Installing `1.5.0` does not expose `transform-batch`. Keep ordinary source-free
generation workflows separate and retain their existing schemas. A transformed
bundle may deliberately contain preserved or explicitly mapped source values;
it is not an anonymity guarantee. Protect its destination as potentially
sensitive and inspect the value-free action/provenance report before sharing.
SQL output is a script artifact and is never executed by transformation.

### Edit Field Decisions Locally

`transform-review SOURCE.csv POLICY.yaml --decide` edits an existing valid
policy in place. For every column it displays the value-free system comment,
observed sensitivity and current action, then requires an explicit
`sensitive`, `non_sensitive`, or `unknown` answer. There is no accept-all or
default answer. Actions, mapping references, unmatched behavior and operator
comments are retained unchanged; serialization may normalize YAML formatting.

The wizard displays the revised review and requires `SAVE` before atomically
replacing the owner-only policy file. Invalid answers, conflicts, timeouts,
or source/policy/mapping changes observed before saving leave the policy
untouched. Each answer has a 60-second timeout, within the command's overall
work budget. Input and prompt output must be terminals; piped answers are
rejected. With `--json`, prompts remain on terminal stderr and the final
`policy_saved` result is emitted on stdout. Run `--trace` separately afterward.

This is policy editing, not data approval: no receipt is issued, no rows are
transformed, and a `non_sensitive` answer cannot override conflicting evidence
or enable preservation. A future approval must revalidate and bind all exact
snapshots again. The wizard currently requires a reviewable policy; it does not
repair an invalid input policy.

Add `--edit-actions` with `--decide` to choose each field's action as well:
`keep` retains its existing configuration; `drop`, `preserve`, `synthesize`,
`substitute`, `replace_text`, and `derive` request the corresponding versioned
policy action. There is no implicit choice. Preservation asks for a reference
and rationale, synthesis for a local generation-policy reference, derivation
for an expression and a JSON array of dependency names. These declarations
are not proof of executable formula/generator validity or permission to retain
source data.

For `derive`, review parses the existing bounded arithmetic syntax (1024
characters, 128 AST nodes) without evaluation. Referenced column names must
exactly match the declared dependencies; missing, extra, dropped or cyclic
dependencies reject. Aggregate calls, attribute access and unsupported syntax
are not row-local formulas and reject. Columns literally named `sum` or
`count` still count as ordinary dependencies when used without a function call.
This preflight does not establish result types, null handling or DECIMAL rounding.

Substitution/replacement asks for mapping JSON using the policy's existing
schema. For example, a local exact-text CSV table uses:

```json
{"kind":"csv","path":"status.csv","source_columns":["old"],"replacement_columns":["new"]}
```

`substitute` also accepts inline entries or a reference to an existing shared
domain. For `replace_text`, JSON `null` selects only the policy's existing
file-wide table; a CSV mapping adds column rules. Existing top-level domains
and file-wide declarations are not silently removed or edited. The wizard
then asks for unmatched behavior: `reject`, `preserve`, or `synthesize`.

Private configuration prompts disable terminal echo on POSIX terminals and
accept a bounded single line (less than 4096 UTF-8 bytes, also subject to the
terminal's line-length limit). Use local CSV tables for larger dictionaries.
No private configuration is included in the displayed review or JSON result.
Newly referenced files are read under the same restricted policy directory
and byte budgets, validated, and checked again before saving. Changed or
invalid references abort without replacing the policy. `--edit-actions`
without `--decide` is rejected.

### Temporal field settings (configuration only)

Use `transform-review SOURCE POLICY --decide --edit-formats` to edit each
field's `temporal_type` metadata. At the hidden JSON prompt, empty input keeps
the current setting and `null` clears it. For example:

```json
{"type":"datetime","format":"%Y-%m-%d","output_format":"%Y-%m-%dT%H:%M:%S%z","source_timezone":"Europe/Samara","target_timezone":"UTC"}
```

`date` fields do not accept timezone settings. Explicit SAVE writes a validated
policy atomically; it creates neither approval nor output data. This setting
does not itself execute temporal conversion. Literal `replace_text` always
ignores field format/timezone metadata and supplies its replacement unchanged.
A separately selected typed Parquet/SQL output may explicitly parse that result
using its output field's `temporal_type`, including declared source/target
timezones. CSV replacement output remains literal; no implicit UTC is applied.

## Database Sources And SQL


| Command | Purpose | Primary output |
| --- | --- | --- |
| `profile-postgres` | Profile an allowlisted read-only PostgreSQL source | Profile JSON |
| `profile-query` | Profile one reviewed PostgreSQL or Trino query as an aggregate-only virtual source | Profile JSON |
| `export-postgres-sql` | Generate and export executable PostgreSQL DDL and INSERT statements | `.sql` file |

Database connection, allowlist, JDBC-style endpoint, qualified wildcard, and
query-source requirements are documented in the
[PostgreSQL](../how-to/postgresql.md) and [Trino](../how-to/trino.md) guides.

## Review-First Agent Flow

| Command | Purpose |
| --- | --- |
| `agent-plan` | Profile and prepare a spec, then stop for review |
| `agent-review` | Inspect a metadata-only approval checklist |
| `agent-advise` | Ask an installed provider for validated spec changes |
| `agent-advisor-request` | Export safe metadata for an external advisor |
| `agent-advisor-apply` | Validate and apply an external proposal |
| `agent-status` | Inspect phase and next action without changing state |
| `agent-approve` | Generate from an exactly approved workspace |
| `agent-recover` | Revalidate and finish an interrupted approval |

See [CLI Workflows](cli-workflows.md#review-first-agent-flow) for the command
sequence and [CLI Automation And JSON](cli-automation.md) for stable response
contracts.

## Utilities

| Command | Purpose |
| --- | --- |
| `examples` | Show complete examples for common workflows |
| `doctor` | Check installation and run a temporary smoke generation |
| `completion` | Generate completion for bash, zsh, fish, or PowerShell |
| `audit-verify` | Verify an HMAC-authenticated MCP audit log |

Aliases:

- `profile-csv-folder` is an alias for `profile-example`;
- `generate-from-csv-folder` is an alias for `generate-from-example`.


<a id="configured-sql-sessions-16-rc"></a>

### Configured SQL Sessions

`test-data-agent transform-batch query-execute` completes a single
owned session. It reads a saved batch profile and a bounded reference file,
captures each configured query once and displays metadata review. When
preservation requires it, the command requests fresh controlling-TTY confirmation,
then issues and consumes an owned temporary receipt for that frozen session.
It validates before retaining output in a new directory in the parent workspace.
Captured inputs and session receipts expire on command completion or failure.
This is not an installed 1.5.0 command or dataset approval. For example, with
authorization to read the configured source and an authored batch profile:

```bash
test-data-agent transform-batch query-execute /path/to/workspace batch.yaml queries.yaml selected-output \
  --max-total-input-bytes 67108864 --max-review-bytes 4194304 \
  --max-output-bytes 67108864 --json
```

The saved reference file can contain this fictional entry; its key must match
a batch input source and its entity must match that input policy:

```yaml
schema_version: "0.1"
queries:
  captured-orders.query:
    adapter: trino
    source_id: trino
    entity: fictional_orders
    query_file: orders.sql
    max_rows: 1000
    max_bytes: 8388608
    max_seconds: 60.0
```

Success writes one schema-1.0 JSON envelope to stdout; bounded value-free review
goes to stderr before execution. Preservation confirmation uses the controlling
terminal, not stdin or an approval flag. SQL output remains an artifact file;
this command never executes generated SQL.

The reference file has `schema_version: "0.1"` and a `queries` mapping keyed by
batch input source reference. Each entry contains `adapter` (`postgres` or
`trino`), `source_id`, `entity`, `query_file`, `max_rows`, `max_bytes` and
`max_seconds`. Query files are bounded relative workspace references. PostgreSQL
source IDs must match administrator configuration; the configured Trino source
ID is `trino`. Endpoints, credentials, callbacks and driver factories are not
accepted in this file. Connection authority comes from existing administrator
environment settings and allowlists.

Capture-specific Trino row and cumulative decoded-result byte limits use the
explicit authorized `max_rows` and `max_bytes`; ordinary profiling defaults
remain unchanged. Metadata retains its existing row ceiling, and statement,
scan, time and transport limits still apply. A caller cannot raise capture
limits above effective transformation policy/session ceilings.

The registered runtime `configured_query_session` MCP tool retains one frozen capture across
review, validation and execution requests. It returns an opaque handle, digest
and metadata for local CLI approval; MCP cannot issue approval. Session expiry,
active-count and lifetime byte admission are bounded. Execution consumes the
existing exact local receipt and publishes to a new child of the owning
workspace. Expiry, refusal and shutdown clean the owned capture; cleanup
failures refuse further work. The server owns the sessions and closes them in
its shutdown handler, including transport failures. The module-level SDK object
does not create sessions; custom embedding must explicitly inject and close its
own session owner. See [MCP session operations](../how-to/mcp.md#configured-sql-sessions-16-rc)
and [session settings](configuration.md#configured-sql-session-bounds-16-rc).

<a id="import-postgres-ddl-local-unreleased"></a>

## import-postgres-ddl (1.9.0rc1)

`1.9.0rc1` adds a bounded local PostgreSQL DDL importer for reviewable generation
recipes. Published stable `1.8.2` does not provide it. The candidate is
published; check the [candidate status](../1.9.0rc1-release-status.md) before
installing it.
It parses metadata only: no SQL execution, database connection, network access,
provider call or generated rows. It requires a local regular UTF-8 input file,
an explicit count per table and seed, and a fresh `.json` destination. Symlinks,
input aliases and overwriting existing files are refused.

From a source checkout, using the entirely fictional example:

```bash
mkdir -p out/ddl-review
test-data-agent import-postgres-ddl examples/postgres_ddl/schema.sql \
  --count 20 --seed 7 --output out/ddl-review/candidate.json
```

Review the saved candidate's field types, relationships, embedded field rules,
synthetic ranges and seed. After that review, generate and independently reload
and validate the saved bundle through the existing commands:

```bash
test-data-agent generate out/ddl-review/candidate.json \
  --seed 7 --format csv --output out/ddl-review/generated
test-data-agent validate out/ddl-review/candidate.json out/ddl-review/generated \
  --output out/ddl-review/revalidation.json
```

The supported subset is deliberately explicit:

| Declaration | Mapping and restrictions |
| --- | --- |
| `CREATE TABLE` | Unqualified, unquoted ASCII identifiers, folded to lowercase; one or more semicolon-terminated statements. Reserved keywords cannot be identifiers. |
| `SMALLINT`, `INTEGER`/`INT`, `BIGINT` | Existing integer fields with bounded synthetic numeric ranges and embedded field rules. |
| `REAL`, `DOUBLE PRECISION` | Existing approximate FLOAT fields; generated values use the existing six-decimal rounding. |
| `DECIMAL(p,s)`, `NUMERIC(p,s)` | Exact DECIMAL, precision 1–38, scale 0–precision, with bounded base-ten ranges. Both arguments are required. |
| `VARCHAR(n)`, `TEXT` | Plain synthetic strings; VARCHAR length 1–256, TEXT synthetic length 1–32. Generation and validation require nonempty strings. |
| `BOOLEAN` | Synthetic true ratio 0.5. |
| `DATE`, `TIMESTAMP [WITHOUT TIME ZONE]` | Synthetic 2020-01-01 through 2025-01-01 ranges; no timezone inference. |
| `NOT NULL` | Required on every non-key column. Primary keys imply NOT NULL. Nullable declarations are refused. |
| `PRIMARY KEY`, `FOREIGN KEY`/`REFERENCES` | Single integer columns; FK types must match and reference declared PKs. Forward references work; cycles, self-reference and shared PK/FK columns are refused. Seed/count/domain admission ensures generated identifiers fit the declared integer type. |
| `UNIQUE` | Only the redundant declaration on the same primary-key column; independent UNIQUE and composite keys are refused because DatasetSpec has no equivalent constraint. |
| `CHECK` | Numeric `field >= number`, `field <= number` or `field = number`, optionally joined by AND in one parenthesis pair. Magnitude at most 1,000,000; integer endpoints must be integral, DECIMAL endpoints fit the declared scale, FLOAT endpoints have at most six effective fractional digits. Checks on key columns are refused. |
| `CONSTRAINT name` | Optional constraint labels are validated, then omitted; their admitted assertions remain executable. |

Default generation ranges are synthetic subdomains of the admitted numeric
constraints, usually 0–1,000 or the nearest bounded interval satisfying a CHECK.
Embedded field rules retain the selected subdomain; DECIMAL keeps exact shape.
This deliberately narrows the generated domain and does not infer a source
distribution. Existing literal/privacy checks may reject a name or bound even
when it is valid SQL. No sensitive field is declassified and no `numeric_measure`
is inferred. In particular, the native INTEGER/INT key bounds currently trigger
that shared safety veto; use the documented BIGINT example or SMALLINT with a
fitting seed/count. This importer does not waive the veto. Candidate validation
uses existing DatasetSpec scalar coercion,
including numeric/boolean text, and rejects empty non-nullable strings. It is
not a PostgreSQL instance validator. Import success does not certify later
generation. DECIMAL candidates report `decimal_generation_privacy_may_refuse`:
safe bounds alone do not prove every sampled interior value is safe. For example,
`DECIMAL(8,4)`, seven rows and seed 0 can pass import yet fail the unconditional
post-solve privacy check. The separate generation operation then refuses without
publishing a bundle. Review and revise the candidate through the existing spec
workflow; the importer never assigns `numeric_measure` or weakens that check.
Editing the spec or overriding the seed requires a fresh review; integer range
rules still reject overflowing keys.

All unsupported constructs fail the complete request: comments, quoted or
schema-qualified identifiers, DEFAULT, SERIAL/identity, string literals,
independent UNIQUE/composite keys, nullable columns, expressions/functions,
strict inequalities, OR, cascading/deferrable references, indexes and other SQL
statements. No constraint is silently discarded.

Admission ceilings are 64 KiB, 8,192 tokens, 16 tables, 128 columns total,
63-character names, 64-character numeric tokens and 256 comparisons. The fixed
grammar admits at most four nested parenthesis levels and cannot recurse over
arbitrary expressions. Stricter inherited byte/cell/column/name limits and one
original cooperative deadline apply through atomic publication.

`--json` returns the existing envelope with counts, fixed assumptions,
`review_required: true` and the explicitly selected artifact path. Human, JSON
and `--debug` errors, including invalid count/seed, unknown options and extra
arguments before the file workflow starts, are value-free. Parser failures use
`invalid PostgreSQL DDL import arguments` and the help command; workflow failures
use fixed reasons such as `unsupported_constraint`,
`unsupported_type`, `key_domain` or `safety_conflict`, never SQL excerpts,
identifiers, literals or raw file exceptions. This local candidate adds no MCP
tool, package-root Python API, dataset approval or release publication.
