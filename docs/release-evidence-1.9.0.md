# 1.9.0 release evidence — preparation

English · [Русский](ru/release-evidence-1.9.0.md)

**Unpublished acceptance checklist.**
**Release scope: stable promotion preparation.**

This document defines the required evidence; it does not report unexecuted
checks as successful. Frozen-head receipts are retained outside the source
under qualification and linked from the release PR. A later source change
requires applicable fresh review. Stable 1.8.2 remains recommended.

## Selected baseline

Signed `v1.9.0rc3` identifies source
`2059d8a58045b148a0f4d2fc82295ffc83e44974`, tree
`77f441cb85dc45f6951f58443f0cb7c580b1d63a`, tag object
`15fa6784a599bb7300107ea41f1d5dc23dbadced`. Its
[published evidence](release-evidence-1.9.0rc3.md) includes source checks,
Ubuntu hashes, installed acceptance and public packages/images/documentation.
Those receipts are RC3 evidence, not acceptance of stable 1.9.0 artifacts.

Preparation starts from freshly fetched main
`03f1929a36f67fbd02fb3e4f041724054d8040e6`. The complete RC3-to-stable diff
must classify every hunk, including already merged #870 documentation.
Only root version metadata and release-facing documentation may change.
Retain all dependency records, runtime/policy except `__version__`, tests,
fixtures, schemas, workflows, build and container bytes.

## Required qualification

- Full `scripts/check_release.sh`: Ruff, mypy, direct safety boundaries,
  pytest/coverage, licenses, compatibility, budgets, schemas and seeded smoke.
- Strict MkDocs and all strict OpenSpec validation.
- Reproducible wheel/sdist with the frozen source commit epoch; independent
  source/metadata/RECORD inspection, clean install and official 1.8.2 upgrade.
- CLI, Python API and supported MCP checks on fictional inputs; record actual
  profiles, dependency versions, output identities and measured limits.
- Independent exact-SHA complete-diff/source/artifact review and applicable PR
  CI. Record head and merge identities separately; equivalent trees alone do
  not supply final-main workflow evidence.
- Final-main CI, Containers, Documentation, Security and Scorecard; exact-main
  no-publish Ubuntu preflight and acceptance of its actual distributions.

## Decision boundary

Local technical readiness can be reported separately from publication GO.
Missing final-main gates, Ubuntu/installed acceptance, blocking defects or
independent review keeps publication NO-GO. A separate owner grant is mandatory
before signed publication, a public tag, GitHub Release, PyPI or images.
`RELEASE_ACCEPTED_COMMIT` and stable documentation/catalog/aliases are not
advanced during preparation. Public artifact verification precedes stable
documentation publication, retention and full-scope verification.

Human security audit, actual external pilots and authenticated external
configuration/provenance remain their own evidence tasks. AI reviews and
operator rehearsals do not close them. No new data/approval authority is added.
