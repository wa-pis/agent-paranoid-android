# 1.9.0rc1 release notes

English · [Русский](ru/release-notes-1.9.0rc1.md)

**Published candidate; public artifacts verified.** Stable 1.8.2 remains
recommended. These notes classify the candidate changes since stable `v1.8.2`.
See [candidate status](1.9.0rc1-release-status.md) and
[release evidence](release-evidence-1.9.0rc1.md) before installing the candidate.

## User-facing changes since 1.8.2

| Class | Change | Scope and limits |
| --- | --- | --- |
| Added | Local `import-postgres-ddl` saves a reviewable multi-table DatasetSpec without SQL execution or a database connection. | Bounded PostgreSQL `CREATE TABLE` subset: non-null scalars, integer PK/FK and simple numeric CHECK constraints. Unsupported constraints fail explicitly; generation is separate. |
| Added | Local `import-json-schema` saves a reviewable DatasetSpec. | Flat JSON Schema 2020-12 objects with required, non-nullable boolean, integer and string fields; explicit entity/count/seed and a new JSON destination. DatasetSpec scalar conversions apply, rather than strict raw JSON Schema validation. |
| Changed | Identifier storage forecasts use the effective seed, domain and pool. | Estimator revision 2 retains old report readability, invalidates old calibration caches and retains low-confidence intervals and execution limits. It does not model elapsed time, RSS or scratch capacity. |
| Fixed | Fictional e-commerce onboarding uses exact DECIMAL money and reconciled order/item totals. | Saved-output and independent SQLite checks, matching EN/RU instructions and repeat validation with the same business rules. Existing example output must be regenerated. |
| Security | Staged-file publication checks identity and cleanup preserves competing replacements. | Detected staging substitution is rejected. This is bounded ownership protection, not a general filesystem transaction. Setup failures close their descriptor and retain an unverified temporary name. |

The [CLI reference](reference/cli.md#import-postgres-ddl-local-unreleased)
and [JSON Schema contract](reference/cli.md#import-json-schema-local-unreleased)
define accepted inputs and refusals. DDL import is metadata interpretation,
not PostgreSQL round-trip compatibility. Nullable or composite keys, cyclic
relationships and unsupported constraints must not be silently approximated.
Privacy classification can still reject an imported spec or its generated
values; an imported schema is not dataset authorization.

## Compatibility and internal stabilization

Existing generation, validation, CLI/MCP and artifact contracts remain the
compatibility target. Python 3.11–3.15 stays the configured support matrix;
exact-source CI and installed-artifact qualification are recorded in the
[release evidence](release-evidence-1.9.0rc1.md), separately from completed public
artifact acceptance and later documentation revisions. Dependency ranges and locked dependency versions are retained.
Existing Trino client
bounds and optional-extra support follow the
[dependency policy](reference/dependency-compatibility.md).

The delivered base also reduces one-to-one relationship validation retention,
consolidates legacy-profile conversion and isolates Parquet cell coercion.
The local stabilization composition shares result-model ownership while retaining
compatibility re-exports and historical pickle imports, bounds provider formula
projection, reuses capacity metadata traversal and numeric dispatch, and shares
CLI relationship presentation and per-batch validation metadata. Existing
callbacks, budgets and seeded behavior remain covered by the recorded checks.
Documentation build cleanup and the prepared inventory guard are maintenance
work, without new user-facing execution authority.

The [qualification handoff](development/1.9.0rc1-readiness.md) records the corrected
`5939563` development-`1.8.2` gate and the later `53bc9ec`/`f86e12b` serialized
comparison: all 60 attempts across ten cases passed, with three repeats per side
preserving spec/data hashes, data-file bytes and row counts. No median API-time
regression exceeded 5%; no end-to-end speedup is claimed. The proposed global
10% code/complexity reduction was not achieved. Cold Parquet ranges and the
28-row banking workload remain explicit limits. Original resource reports keep
their source, environment and admitted caps. Final complete-candidate gates,
artifact checks and the exact-SHA qualification receipt are recorded separately
in the [release evidence](release-evidence-1.9.0rc1.md).

## Migration from 1.8.2

1. Keep the stable 1.8.2 environment for normal use. Check the candidate's
   publication and public-acceptance state before installing it into a separate
   evaluation environment.
2. Regenerate fictional e-commerce output with the matching checkout, preserve
   the original generation report, and pass the same business rules when
   validating again. Do not mix earlier rounded-money output with the repaired
   exact-money example.
3. Retain the spec, rules, seed and recorded package/dependency environment when
   comparing datasets. Generated values and bytes are not promised identical
   across package, Python, dependency, locale or serializer changes.
4. Recalibrate estimator-revision-2 forecasts. Old report readability does not
   make an old calibration cache or historical measurement current evidence.
5. Review imported specs before generation. Treat unknown semantics as unknown;
   rejected DDL/JSON Schema features require an explicit supported specification,
   not a bypass of privacy, constraint or resource checks.

## Remaining debt and acceptance boundaries

Human security audit, participant onboarding/ETL usefulness, authenticated Trino
configuration provenance, independent competitor comparison and larger
relational capacity remain separate evidence tasks. A fictional example or
passing fake-driver test cannot satisfy them. Current measurements do not raise
generation defaults or prove unlimited scale. See
[known issues](known-issues.md) and the
[historical preparation checkpoint](development/1.9.0-preparation.md).

Source rows remain excluded from synthetic generation. Database access remains
read-only, allowlisted and bounded; provider/transport summaries remain safe.
Selective transformation remains a separate mixed-origin route under its
existing per-field rules and local approval receipts. Neither release
preparation nor automated acceptance approves a dataset or activates a new
transformation extension.
