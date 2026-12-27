# Change Proposal: import-json-schema-metadata

## Summary

**CLI candidate implemented; draft PR preparation authorized, not released.** Define one
bounded, local JSON Schema subset that produces a reviewable, source-free
`DatasetSpec` candidate. This is the JSON Schema slice of the roadmap's P2
next-minor proposal, not SQL DDL import or release approval.

Base: fetched `origin/main`, `6ec9ddbf60aa9d226203f81d4cf243665301e787`.
The new branch `codex/propose-json-schema-import` started clean on that SHA,
ahead/behind 0/0. PR #814 and the dirty relational-measurement worktree are
separate and preserved. No existing generic importer or proposal was found:
DatasetSpec/advisor schema export and `adapters/json_profile.py` are different
contracts.

## Motivation

Schema-only users should be able to prepare deterministic test data without
source rows, database access or an AI provider. A deliberately small subset
keeps unsupported semantics visible and avoids a new general-purpose schema
engine. Demand, onboarding usefulness and broader dialect support remain
unverified; this proposal makes no participant-pilot claim.

## Scope

- One UTF-8 JSON schema for one flat object, dialect 2020-12 explicitly named.
- All properties required and non-nullable; boolean, bounded integer and
  positive-length plain string fields.
- Explicit caller-selected entity name, row count and seed; deterministic
  mapping using existing typed models, rules, safety and budget owners.
- Strict refusal of unsupported constructs and value-bearing dictionaries;
  admitted generation constraints map through DatasetSpec's existing scalar
  normalization rather than a new raw JSON Schema instance validator.
- A proposed capability delta, mapping design and executable acceptance plan.
- A local CLI consumer for saving a reviewable JSON spec, with stable bounded
  capture, atomic no-overwrite publication and sanitized workflow results.

Nested data, optional-property omission, nullable unions, references, schema
composition, FLOAT/
DECIMAL/date/format inference, enum/default/example reuse, SQL import, generation
by the pure mapper are outside the first subset. The separate CLI consumer
publishes only its candidate spec. There is no new MCP tool, package Python
export, DatasetSpec version or dependency here.

The saved candidate retains existing DatasetSpec validation behavior. Boolean
fields accept `0`/`1` and boolean text such as `"true"`; integer fields accept
integer text such as `"3"`, while an integral float such as `3.0` may be refused.
The import result's fixed `datasetspec_scalar_coercion` assumption exposes this
limitation when the schema contains boolean or integer fields; results for
string-only schemas omit it. Default valid generation still produces correctly
typed rows conforming to the admitted bounds and lengths. Integer-bound
enforcement and null/empty-string refusal remain unchanged. No core model,
validator or safety behavior changes.

## Safety Impact

Read only the caller's single admitted schema document. Never follow `$ref`,
URIs, adjacent files, databases, plugins or providers. Preserve unknown semantics;
names and constraints do not establish non-sensitive evidence or preservation
permission. Existing literal/name/privacy checks may reject a mapping. Return
no partial candidate and no offending values in errors. Imported bounds remain
subject to the same generation, validation and publication policy as other specs.

## Compatibility And Decision Gate

This change adds an unreleased CLI contract while changing no accepted
baseline or published release.
It follows [source-free generation](../../../docs/adr/0002-source-free-generation.md),
[layered policy](../../../docs/adr/0003-layered-typed-core.md),
[evidence/spec separation](../../../docs/adr/0004-profile-spec-evidence.md) and
[explicit budgets](../../../docs/adr/0015-resource-limits.md); no ADR is superseded.
The owner accepted the required, non-nullable first subset, then the local CLI
implementation and bounded staging guard in this conversation. The CLI is
registered in the candidate checkout. The owner subsequently authorized
commits, branch push and a draft PR, including CI fixes; merging and release
remain separate steps. Read [design.md](design.md), [tasks.md](tasks.md) and the
[proposed capability](specs/json-schema-import/spec.md) before deciding.
