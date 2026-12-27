# JSON Schema importer: development baseline and archive

Recorded 2026-12-27 (Europe/Samara), against fetched default `origin/main`
`91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f`, with retained local checkpoint
`79bc278ec852b2948fc99e433508ea4029bc2b9a`. This reconciliation records the
development implementation merged in
[PR #815](https://github.com/wa-pis/agent-paranoid-android/pull/815).
The published stable 1.8.2 package does not include `import-json-schema`.
Package publication and acceptance remain separate from this source baseline.

## Complete baseline reconciliation

Normal `openspec archive import-json-schema-metadata --yes --json`, with
`TZ=Europe/Samara` and `OPENSPEC_TELEMETRY=0`, integrated all **four requirements
and 16 scenarios** into `openspec/specs/json-schema-import/spec.md` and moved
the change to `openspec/changes/archive/2026-12-27-import-json-schema-metadata`.
Specification updates and validation were not skipped. The capability did not
exist in the fetched baseline. Its Purpose explicitly records development,
unreleased scope.

The complete delta body is reconciled, rather than only its headings. Eight
explicit phase-only replacements remove obsolete proposal/future-work wording
and distinguish reviewed development delivery from published-package acceptance.
The [source-bound manifest](evidence/2027-json-schema-import-archive.json)
records every exact replacement, the historical delta-body hash and the
normalized baseline-body hash. No other requirement or scenario text changes.

The implementation and test anchors below use the fetched source SHA; these
are inspections of existing code and regressions, not new test executions.

| Requirement | Scenarios | Existing implementation |
| --- | ---: | --- |
| Bounded local metadata-only subset | 2 | [Pure mapper][mapper], [root/field admission][schema] and [scalar mapping][field] |
| Translate null and bound constraints through existing policy | 7 | [Typed candidate, safety/rule checks and conditional assumptions][schema]; [non-nullable fields and integer rules][field] |
| Bound capture and parsing with sanitized refusal | 2 | [Fixed import limits][limits], [bounded decoder][decode], [single stable capture][capture] and the documented delivery boundary |
| Explicit review-only local CLI publication | 5 | [Required command options][parser], [CLI result/error handling][dispatch], [file workflow][consumer], [transport boundary][boundary] and [atomic writer][writer] |

| Scenario | Existing source and regression evidence |
| --- | --- |
| Explicit flat scalar schema | [Mapper][mapper]; [independent generated-row types, bounds, deterministic mapping and repeatability][test-generated] |
| Unsupported semantics | [Exact admitted root/field keys][schema]; [unsupported root declarations][test-unsupported] and property-declaration cases in the same suite |
| Existing scalar normalization | [Conditional `datasetspec_scalar_coercion` assumption][schema]; [DatasetSpec boolean/integer characterization][test-scalar] |
| String-only candidate | [Conditional assumption membership][schema]; [boolean/integer/string-only cases][test-assumptions] |
| Generated-row conformance | [Scalar generation mapping][field]; [separate native-type, range and length assertions][test-generated] |
| Required non-nullable scalar | [Field construction][field]; [null/empty-string refusal][test-nonnullable] and adjacent required-cell cases |
| Nullable declaration exceeds current mapping semantics | [Exact scalar declaration admission][field]; [nullable-union refusal][test-nullable] |
| Inclusive integer constraints | [Numeric distribution plus `FieldRule`][field]; [type-correct out-of-range business-rule tampering][test-bounds] |
| Safety conflict | [Name admission][name] and [shared final safety/rule checks][schema]; [existing sensitivity veto][test-privacy] |
| Parsing or walking exceeds admission | [Decoder][decode] and [original budget through mapping][mapper]; [malformed/duplicate/nonfinite/token refusal][test-decode], configured-limit and late-final-check cases in the same suite |
| Documentation does not publish a consumer | [Explicit local/unreleased command scope][cli-docs] and exact-source delivery below. This is a delivery/acceptance distinction; no documentation test or import run establishes release permission. |
| Explicit candidate save | [File workflow][consumer] and [value-free CLI result][dispatch]; [saved-spec/envelope checks][test-save] and adjacent repeatability/separate-generation cases |
| Existing or racing destination | [No-overwrite writer][writer] and [path/capture workflow][consumer]; [existing/racing-destination preservation][test-collision] and alias/link/non-regular cases in the same suite |
| Staging setup fails before identity is available | [Descriptor setup and guarded cleanup][writer]; [four parametrized `fstat`/`fdopen` failure/replacement cases][test-setup] |
| Changed or expired capture | [Stable capture][capture] and [identity-limited writer rollback][writer]; [original capture/mapping/publication deadline][test-deadline], [capture-mutation cases][test-capture] and cancellation/replacement cases in the same suite |
| Sanitized CLI failures | [Fixed file errors][consumer], [dispatch][dispatch] and [transport boundary][boundary]; [human/JSON/debug operating-system, internal and cancellation failures][test-sanitized] |

The accepted subset remains flat, required and non-nullable: boolean, bounded
integer and bounded plain string. Imported constraints use existing DatasetSpec
generation and scalar normalization. Raw JSON Schema instance validation,
broader dialects, SQL DDL, references, literal reuse, Python/MCP exports and
automatic generation are outside this baseline. Import does not obtain source
rows, database/provider access or preservation authority.

## Exact reviewed development delivery

Reviewed head `2ebc8c622c1222ce96dea3c41478bb4eacb79456` and merge
`f45035920c4d4bc372728ff5543eed6e1a65f790` share tree
`fce3792bdad3c796176b28661aac0e7aef1a781d`. Their equality was checked directly
from local Git objects. PR #815 records three independent agent technical
review scopes and resolution of the staged-descriptor setup leak and scalar
validation overclaim on the corrected head. No remaining concrete finding was
reported within those scopes. This is not a human audit or a claim of a GitHub
approving review.

The PR's final exact-head record reports **51 successful checks, five conditional
publication/release skips and no failed or pending checks**, with Python
3.11–3.15 coverage, wheel/optional/minimum-dependency, integration, container,
security and documentation checks. Its
[head CI run](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52142358191)
and the separately reread successful
[Read the Docs status](https://agent-paranoid-android--815.org.readthedocs.build/en/815/)
retain that exact head's identity. Conditional skips are not performed checks.

Read-only GitHub workflow metadata was reread for the exact full merge SHA.
All five push workflows completed successfully:

- [CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52144416821)
- [Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52144416894)
- [Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52144416830)
- [Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52144416774)
- [OpenSSF Scorecard](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52144416819)

The PR also records the corrected candidate's full local
`scripts/check_release.sh`: **7,745 passed, 34 skipped, 92.88% coverage against
the 85% gate**, plus 28 direct-API boundary cases and the existing ancillary
checks. Those historical local results and the 707 focused premerge cases are
not rerun or re-dated by archival. The source integration and applicable
CI/coverage/release-script gates close only for this reviewed development
delivery. A package containing this importer has not been published or accepted
through this reconciliation.

## Historical integrity and limits

All four original proposal, design, tasks and capability-delta files retain
their source bytes and modes, also equal to the reviewed head and retained
local checkpoint. Their 20 completed tasks, two unchecked final gates and
earlier local-only statements remain historical snapshots. The separate
[disposition](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/archive/2026-12-27-import-json-schema-metadata/disposition.md)
records current baseline and scoped development-delivery closure.

The manifest binds all four source/archive pairs and all 20 retained historical
and test activation patches. Archive bytes are compared directly with their
source-commit bytes; the complete normalized baseline body occurs once.
The [current inventory](roadmap-2027-openspec-inventory-current.json) contains
five remaining active changes. Their historical Trino settings, external
profile provenance, human-review and participant-pilot gaps remain open.

This bookkeeping changes no runtime, dependency, source access, source-row
disclosure, budget ceiling, receipt authority, approval, registration,
activation, version or release publication. The shared writer's guard remains
bounded mutation detection, not a universal filesystem transaction or atomic
compare-and-remove primitive; rollback-backup cleanup is unchanged. No live
database/provider activity, operational receipt, dataset approval, capacity
measurement or successful runtime/release gate is rerun for this archive.

## Local bookkeeping validation

The documentation and inventory suites passed **86 tests**. Strict OpenSpec
validation passed all **34 entries**, with zero failures. Strict MkDocs,
Ruff on the changed documentation test and Git whitespace checks passed.
These checks validate this reconciliation and its preserved contracts;
runtime/release gates and capacity measurements were not repeated.

[mapper]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/src/test_data_agent/adapters/_json_schema.py#L47
[schema]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/src/test_data_agent/adapters/_json_schema.py#L104
[field]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/src/test_data_agent/adapters/_json_schema.py#L163
[name]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/src/test_data_agent/adapters/_json_schema.py#L93
[limits]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/src/test_data_agent/adapters/_json_schema_decode.py#L34
[decode]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/src/test_data_agent/adapters/_json_schema_decode.py#L191
[capture]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/src/test_data_agent/io/_json_schema_import.py#L142
[parser]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/src/test_data_agent/cli_parser.py#L323
[dispatch]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/src/test_data_agent/cli_commands.py#L140
[consumer]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/src/test_data_agent/io/_json_schema_import.py#L56
[boundary]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/src/test_data_agent/cli.py#L340
[writer]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/src/test_data_agent/io/path_policy.py#L122
[cli-docs]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/docs/reference/cli.md#L77
[test-generated]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_import.py#L72
[test-unsupported]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_import.py#L208
[test-scalar]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_import.py#L124
[test-assumptions]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_import.py#L106
[test-nonnullable]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_import.py#L150
[test-nullable]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_import.py#L167
[test-bounds]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_import.py#L138
[test-privacy]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_import.py#L249
[test-decode]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_import.py#L299
[test-save]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_cli.py#L109
[test-collision]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_cli.py#L365
[test-setup]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_io_path_policy.py#L132
[test-deadline]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_cli.py#L450
[test-capture]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_cli.py#L538
[test-sanitized]: https://github.com/wa-pis/agent-paranoid-android/blob/91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f/tests/test_json_schema_cli.py#L648
