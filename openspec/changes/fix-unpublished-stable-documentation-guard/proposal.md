# Change Proposal: fix-unpublished-stable-documentation-guard

## Summary

Correct the release-documentation guard so an explicitly unpublished numeric
stable preparation can retain the currently verified stable recommendation.
Prepare the correction as `1.9.0rc3`, without publication. The accepted runtime
comparison remains signed `v1.9.0rc2`; RC3 must earn its own exact-source and
artifact acceptance.

## Motivation

`BLOCKED_STABLE-DOC-GUARD-1` reproduces when the active project version is
`1.9.0` and the verified stable guidance remains `1.8.2`: the current entrypoint
check requires an RC suffix whenever those versions differ. Advancing public
pins to satisfy that assumption would misrepresent an unpublished release.
The guard correction changes release-validation behavior, so it is isolated in
a new candidate rather than folded into a version/documentation-only stable
promotion.

## Scope

In scope:

- Distinguish candidate and numeric stable preparation through strict paired
  README, status and evidence markers, retaining the existing stable guidance.
- Regress the actual documentation guard for valid preparation and contradictory
  publication, status, version or installation claims using temporary fixtures.
- Set only candidate version metadata to `1.9.0rc3`; retain Beta maturity,
  dependency resolution and the accepted application runtime.
- Prepare truthful RC3 status/checklist and EN/RU entrypoint notices, with fresh
  head review, checks and no-publish artifact qualification recorded externally.

Out of scope:

- Stable `1.9.0` version metadata, catalog/pin/default promotion or selecting
  unpublished RC3 as an accepted stable baseline.
- Tags, accepted-commit settings, GitHub Release, PyPI, GHCR or formal release
  documentation publication. Those require a separate release decision.
- Runtime behavior, dependencies, workflows, schemas, fixtures, new source
  access, transformation activation or changes to the six existing proposals.
- Rewriting RC1/RC2 publication history or reusing their acceptance as RC3 proof.

## Safety Impact

No source rows, PII, credentials, database access or dataset artifacts are used
or added. Regression inputs are bounded temporary documentation fixtures.
Generation, determinism, read-only SQL, disclosure limits and local preservation
approval remain unchanged. Candidate preparation grants no dataset consent,
source authority or new transformation activation.

## Compatibility

CLI, Python, MCP, DatasetSpec, artifact and dependency contracts remain the
accepted RC2 contracts; the only application source change is `__version__`.
Stable `1.8.2` remains the recommended public installation and documentation
default. Published RC2 remains separately available. Technical AI checks cannot
close human audit/pilot/provenance or numerical refactoring tasks.
