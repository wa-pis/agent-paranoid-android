# 1.9.0rc1 release notes

English · [Русский](ru/release-notes-1.9.0rc1.md)

**Unpublished candidate preparation.** Stable 1.8.2 remains recommended.
These notes classify the delivered development changes since stable `v1.8.2`;
they do not announce publication. See [candidate status](1.9.0rc1-release-status.md)
and the [pending acceptance checklist](release-evidence-1.9.0rc1.md).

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
final exact-candidate results are pending. Dependency ranges and locked
dependency versions are unchanged by this preparation. Existing Trino client
bounds and optional-extra support follow the
[dependency policy](reference/dependency-compatibility.md).

The delivered base also reduces one-to-one relationship validation retention,
consolidates legacy-profile conversion and isolates Parquet cell coercion.
The separate stabilization wave targets internal duplication, complexity,
deferred import coupling and documentation-build lifecycle. Its final integrated
source and measurements are still pending. No new public feature, blanket code
reduction or runtime speedup is inferred from those refactors. Original resource
reports retain their source, environment and admitted workload caps; they are
not new measurements of the final candidate.

## Migration from 1.8.2

1. Keep the stable 1.8.2 environment for normal use until a candidate is accepted
   and made available. This preparation supplies no public RC installation.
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
