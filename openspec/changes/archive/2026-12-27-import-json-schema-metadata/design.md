# Design: import-json-schema-metadata

## Status And Ownership

Scope accepted for private implementation, not a delivered public contract.
Keep the mapping pure and below
I/O/transport composition, following the existing adapter/model ownership in
the implementation map. The local private candidate is owned by
`adapters/_json_schema.py`, with bounded decoding in `_json_schema_decode.py`;
neither is a supported public import. Reuse `core.field`,
`core.distribution`, `core.dataset`, `rules.models.FieldRule`,
`rules.contract.validate_business_rules_for_spec` and `safety.assert_spec_safe`.
Do not overload profile detection, advisors, SQL or transformation code.

The private entry accepts already captured bytes and requires the caller's
original `GenerationBudget`. Inspection found that
`core.serialization.load_limited_json` has no duplicate-key or pre-conversion
numeric-token hooks; keep its established consumers unchanged. The private
decoder uses bounded UTF-8 capture decoding and standard-library JSON hooks
instead. A future admitted local-file adapter owns capture and may reuse
`core.limits.read_limited_text` only where its guarantees match. The mapper
performs no I/O. Later publication reuses existing artifact/path policy and is
a separately tested consumer. The local CLI consumer below is registered only
in this unreleased checkout; no package Python or MCP consumer is added.

## Supported Input And Mapping

Require the exact `$schema` identifier
`https://json-schema.org/draft/2020-12/schema`, without fetching it. Root keys are
only `$schema`, `type`, `properties`, `required`, `additionalProperties`;
`type` is `object`, `additionalProperties` is false, and `required` is a unique
list containing exactly the declared property names. There is one flat entity.
Reject missing dialect, extra required names, optional fields and empty schemas.

Property schemas permit `type` and only the applicable bounds below. A type is
one supported scalar name. Reject null, all type unions and booleans as schemas.
Require strict JSON integers, excluding booleans, for integer/length bounds.

| Accepted property | Proposed DatasetSpec mapping |
| --- | --- |
| `boolean` | `FieldType.BOOLEAN`, existing boolean distribution with explicit synthetic `true_ratio=0.5` assumption |
| `integer` with both inclusive `minimum` and `maximum` | Require integral endpoints with `-1,000,000 <= minimum <= maximum <= 1,000,000`; map to INTEGER numeric distribution at scale 1 **and** embedded existing `FieldRule` minimum/maximum |
| `string` with both `minLength` and `maxLength` | Require `1 <= minLength <= maxLength <= 256`; map to STRING `string_pattern` with those lengths |

Every mapped field has `nullable=False` and `null_ratio=0.0`. These describe the
admitted schema and synthetic generation policy, not an observed frequency.

This importer translates generation constraints into DatasetSpec. It does not
provide strict raw JSON Schema instance validation or claim equivalent
acceptance of arbitrary supplied rows. Later DatasetSpec validation retains its
existing scalar normalization: boolean fields accept `0`/`1` and boolean text
such as `"true"`; integer fields accept integer text such as `"3"`, while an
integral float such as `3.0` may be refused. The import result reports the fixed
`datasetspec_scalar_coercion` assumption when any boolean or integer field is
present; a result for a string-only candidate omits it. Default valid generation
produces native boolean/integer values and strings that conform to the admitted
bounds and lengths. This changes no core model, validator or shared safety behavior.

Entity name, positive row count and non-negative seed are explicit caller inputs
subject to existing models/limits. Preserve every accepted field, sort fields
by name and construct rules in that order. Do not infer identifiers, primary
keys, relationships, source distributions, semantics, precision or observed
counts. Set no `numeric_measure` override and grant no privacy clearance.

Required property presence differs from null allowance in the
[validation vocabulary](https://json-schema.org/draft/2020-12/json-schema-validation#section-6.5.3).
The all-required, non-nullable subset fits the current full-row model; `required`
never maps to `nullable`. The proposed narrower subset is an importer policy,
not a claim that the JSON Schema dialect forbids optional properties or other types.

Numeric distributions alone are insufficient for validation: the current schema
validator checks numeric types using existing normalization but not their bounds.
Embed existing field rules and run rule/spec validation, rather than treating
distribution-drift reporting as enforcement. The emitted candidate must pass the
shared safety checks. Reject sensitive/name/content conflicts that prevent this
mapping; never clear a flag,
scale a literal or choose a different generator to bypass a rejection.

## Explicit Unsupported Constructs

Reject all other keywords at their location, including `enum`, `const`,
`default`, `examples`, title/description/comment annotations, `$id`, definitions,
all references, composition/conditionals, objects/arrays, null/type unions,
`number`, exclusive bounds, `multipleOf`, `pattern`, `format` and content
encodings. Never copy or interpret their values. Refuse unsupported assertions;
translate admitted constraints through the documented existing DatasetSpec
generation and normalization rules.
An extension needs its own scoped semantic and safety evidence.

FLOAT rounds values in the current generator, and exact DECIMAL requires
precision/scale unavailable from a generic number declaration. The current
schema validator treats an empty string as null and skips type/length checks
for nullable fields; numeric field rules also skip that sentinel. Admitting
nullable unions would therefore allow invalid empty strings through existing
validation for integer, boolean and positive-length string schemas. Refuse
nullable unions in this first subset. Supporting them needs a separately scoped
mapping contract and acceptance evidence; do not change the shared
sentinel behavior within this proposal. Non-nullable fields must reject both
null and empty strings. These are reasons for this initial refusal policy, not
planned changes to existing validation contracts.
References and dialect identifiers are specified by the
[core vocabulary](https://json-schema.org/draft/2020-12/json-schema-core#section-8.2.3);
this importer intentionally implements no resolution mechanism.

## Resource And Failure Contract

Proposed first-import ceilings are 256 KiB captured bytes, depth 8, 4,096 decoded
nodes, 128 properties, 64 ASCII characters per name and 64 ASCII bytes per numeric
token, including any sign, decimal point and exponent. Names must match
`[A-Za-z_][A-Za-z0-9_]*` and pass existing field/entity/reserved-name and content
checks. Output candidate size and validation work remain bounded independently.
Use the smaller of these ceilings and any inherited administrator/request limits;
pass one original cooperative deadline through read, decode, walk, mapping and
final safety/rule validation. No truncation or automatic increases.

For the private bytes-only step, inherited input file/total-byte, JSON depth,
cell-count, column-count and cell-character limits narrow the corresponding
ceilings. Cell width also narrows generated string length and numeric-token
width. Output row count and seed retain the existing generation limits.
Node accounting includes the root, containers, scalar values and object keys.
UTF-8/depth scans check time per 4,096-byte/character chunk; duplicate-key,
numeric-conversion and node walks check during traversal. Final safety receives
the same budget. The existing rule/spec validator has no budget parameter; its
bounded field-rule preflight is bracketed by original-deadline checks. This
does not promise interruption inside that synchronous call.

Byte/depth admission must precede recursive object construction; enforce the
remaining node/property limits while walking. Numeric-token admission must
precede numeric conversion. Reject duplicate object keys, malformed UTF-8/JSON,
non-finite numbers, numeric tokens beyond that ceiling and non-object
nodes without echoing parser exceptions. Existing helpers must be inspected for
these exact guarantees before reuse; do not assume an after-parse check bounds
parser memory. These ceilings are not a hard RSS or native-parser preemption claim.

Errors use a fixed reason code and may include a bounded numeric node/property
index when known, never a raw key, filename, URL, literal, schema excerpt or nested
exception. The current private implementation omits locations. Return one
typed candidate plus value-free counts/assumptions on success; on failure return
no candidate. No file writes or generated rows occur during pure import.

## Acceptance And Alternatives

Future tests must independently check generated fictional rows against the
accepted input constraints, including tampered integer rows rejected by existing
business validation. Check required presence, rejected nullable declarations and
null/empty-string rejection for every admitted scalar, deterministic spec/seed
behavior, every refusal, privacy vetoes, duplicate keys and each budget/deadline boundary.
Cover existing boolean/integer normalization separately from generated-row
conformance, including the conditional `datasetspec_scalar_coercion` assumption.
Guard network/database/provider/generation calls during import. Later consumer
tests must preserve inputs, no-overwrite publication and sanitized errors.

Do not add a generic schema engine, reference resolver or dependency merely for
this subset. Literal enums and approximate FLOAT mapping are deferred rather
than accepted with weakened privacy or precision. Optional-field support needs
an explicit omission model or a separately reviewed narrowing contract.

## First CLI Consumer — Local Implementation, Unreleased

The first local consumer saves one reviewable spec, leaving generation as a
separate operator action. The owner accepted this contract for local
implementation, including the bounded staging identity/cleanup guard. Command
registration in this checkout is not publication or release acceptance.

### Invocation And Result

Local checkout invocation (unavailable in the published stable 1.8.2 package):

```text
test-data-agent import-json-schema schema.json --entity widgets --count 100 --seed 7 --output dataset_spec.json
```

One positional local input and `--entity`, `--count`, `--seed`, `--output` are
required. Reuse positive/non-negative argument parsers plus the private mapper's
strict name/count/seed admission. Accept a `.json` output only; no YAML selection,
stdin/stdout document mode, URI fetching, additional inputs, external rules,
provider options or `--overwrite` in this first contract. Existing destinations
are always refused; choose a fresh destination to save another candidate.
The accepted JSON Schema subset and all existing limits remain unchanged.

Return success only after publishing the complete DatasetSpec, including its
embedded integer field rules and explicit seed. A small typed workflow summary
contains `entity_count=1`, `field_count`, planned `row_count`, fixed assumption
labels and `review_required=true`; it contains no schema, field/entity names,
input path, source literals or rows. Human output reminds the operator to review
the saved spec. Under global `--json`, use the existing `CliSuccessResponse` 1.0
envelope with that summary as `result` and the explicitly selected destination
as the only artifact. The native handler constructs that same envelope inside
the sanitized boundary and expands the selected destination without reopening
or statting the published file. Do not invent a new envelope or print the spec to stdout.
Saving the candidate is not dataset approval, generation, fidelity evidence or
an inference of non-sensitive status.

### Ownership And Capture

Use the existing parser/dispatch direction: `cli_parser.register_dataset_commands`
declares options, `cli_commands` delegates, and a small schema-specific I/O
workflow owns file capture and publication. Keep the pure private mapper and
shared safety/model owners below that workflow. Do not export a public package
function, add source auto-detection or register an MCP tool in this step.

Create one finite `GenerationBudget` before filesystem preflight. Pass that
same object through capture, the private importer, safety checks, serialization
and writer publication callbacks. Use the smaller of fixed importer byte caps
and the existing administrator file/total-byte limits; do not borrow or reset a
profiling/database budget. Request count and seed remain generation metadata.

Reuse `io.path_policy.open_regular_file` for descriptor-based, componentwise
no-follow access and regular-file admission without blocking on a FIFO. Add a
small bounded binary capture loop: inspect `fstat` before reading, refuse
oversize before allocation, read checked chunks of at most 4,096 bytes with
remaining-cap-plus-one overflow detection, and check before/after reads including
EOF. Compare device/inode/mode/size/mtime_ns/ctime_ns on the same descriptor
before and after, and compare the final named-path identity through the secure
path helper. A detected mutation/replacement fails before parsing/publication.
Pass the captured bytes directly to the importer; never reopen the schema for
mapping or read references/adjacent files. No persistent source snapshot is
needed. These checks are bounded mutation detection, not a filesystem-wide
snapshot or a promise to prevent concurrent external edits.

`core.limits.read_limited_text` does not provide that contract: it performs a
separate path read and has no original-deadline or capture-version checks.
`open_regular_file` provides no byte cap or stability checks by itself. Existing
transformation mapping capture is a pattern to inspect, not a dependency that
imports transformation permission or receipt semantics into this workflow.

### Destination And Failure Contract

Reuse `io.workflows.ensure_paths_distinct` for resolved-path and existing
hardlink-alias refusal. Reuse secure output inspection for an absent regular-file
destination; reject an existing destination, dangling/final/parent symlinks and
non-regular paths. Cheap suffix/alias checks precede capture; perform output
preflight after successful import to avoid creating output parents for invalid
schemas. Input/output races must remain harmless through final publication.

Call `io.artifacts.write_dataset_spec_artifact` with the original budget and
explicit `overwrite=False`; never rely on its current `overwrite=True` default.
It already delegates bounded text to the descriptor-relative atomic writer.
That writer, rather than a path-existence check, must enforce no-overwrite at
installation. Reuse private staging mode 0600, secure parent handling and
identity-limited rollback on a late deadline/cancellation. If rollback identity
checks detect that the published file was replaced, preserve that replacement
and fail. These checks do not detect every concurrent staging/path edit. Never
broaden cleanup to the input, neighboring files or created parent directories.
Parent directories created by preflight may remain. Unsupported secure
filesystem primitives fail closed; claim no universal power-loss/crash transaction.

The original inventory identified a separate gap in normal-success staged-entry
checks and final temp-name cleanup. The local writer guard now pins the original
descriptor, compares the staged entry before installation and destination after
installation/callbacks, and only unlinks an entry with the captured owned identity.
Setup failures always close the staged descriptor, including a failure to obtain
its identity with `fstat`. If that identity is unavailable, the temporary entry
is retained rather than risking deletion of another writer's replacement.
Targeted staging-substitution cases verify refusal and preservation. This is
bounded mutation detection, not an atomic compare-and-remove primitive or proof
against arbitrary concurrent edits. Existing overwrite/rollback interfaces stay
compatible; rollback-backup cleanup is outside this focused change.

Existing output/input helpers and generic CLI file exceptions can include raw
paths. The workflow must translate expected read/stat/path/parser/model/
serialization/publication errors into a small fixed safe reason before generic
CLI handling, without input values or nested exceptions. Reuse existing CLI
error envelopes/exit conventions (invalid input/path: 2; I/O: 74; cancellation:
130), not new envelope versions. Human, `--json` and `--debug` output must not
disclose raw schema values, keys, paths or wrapped exceptions on these expected
failures after argument parsing. Unexpected workflow failures must return the
existing `internal_error`/70 contract with fixed text, without reaching the
generic raw traceback branch under `--debug`. This boundary needs explicit
regression coverage before registration; bounded normal output alone is not
privacy evidence. Existing unrelated command behavior stays unchanged.

### Executable Acceptance And Delivery Gates

Require temporary fictional-file tests for successful capture/import/publication,
reload through existing `load_dataset_spec`, embedded integer rules, seeded
independent generated-row conformance, and human/JSON summary contracts. The
import command itself must make zero generation, database, network or provider
calls. Cover input identity/content hashes, malformed/unsupported/privacy failures,
same-path/resolved/hardlink aliases, input/destination/parent links, FIFO/directory
refusal, capture mutation/replacement/EOF expiry and every inherited byte limit.
Verify an existing destination is preserved and a racing new destination at
serialization or final link is never overwritten. Expire the original budget
after serialization and after installation; test catchable cancellation and
third-party replacement during rollback. Exercise substituted staging entries
at installation and cleanup; these targeted cases accompany the new guard.
Cover setup failures before buffered-handle creation, descriptor closure and
retention of an entry whose owned identity could not be established.
Check temp cleanup/permissions and
unrelated-file preservation without asserting global transaction guarantees.
Add parser/help/completion/public-contract tests and update EN/RU command docs
only with reviewed registration. Executed local checks and remaining delivery
gates are recorded in `tasks.md`; these are not published release evidence.
