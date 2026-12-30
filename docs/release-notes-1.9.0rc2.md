# 1.9.0rc2 release notes

**Unpublished candidate preparation.** Stable 1.8.2 remains recommended.
See [candidate status](1.9.0rc2-release-status.md) and the
[acceptance checklist](release-evidence-1.9.0rc2.md) for pending qualification.

## Why RC2 is required

RC2 retains the runtime accepted in published `v1.9.0rc1` at
`21e4b9c80f3ee7c5a439bc27222326569c457879`. Three test-only repairs in
[PR #844](https://github.com/wa-pis/agent-paranoid-android/pull/844) restore
historical activation-patch composition after publication wording changed and
cover quiet controlling-TTY process startup within the existing deadline.
Test changes are outside the version/documentation-only stable-promotion
exception, so this composition requires a new candidate and full acceptance.

The fixed delta is the publication-documentation overlay fixture, its test
composition and the TTY-startup regression, plus release-version/docs metadata.
The 15-second shared deadline and existing safety assertions are retained.
There is no runtime, dependency, API, artifact-contract or transformation
activation change from RC1. The runtime changes proposed in PRs #838, #839 and #840
are excluded.

## Compatibility and migration

The [RC1 release notes](release-notes-1.9.0rc1.md) retain the user-facing changes
since stable 1.8.2, including bounded DDL/JSON Schema import, identifier forecasts
and exact-money example corrections. Follow the same
[migration guidance](release-notes-1.9.0rc1.md#migration-from-182); RC2 adds no
runtime migration step. Python 3.11 remains the minimum, and dependency ranges,
extras and locked versions are unchanged.

Exact-source review, full gates, Ubuntu no-publish artifacts and actual
installed-artifact acceptance remain pending for RC2. RC1 results keep their
original identity. No RC2 installation command or publication is authorized by
this preparation; normal installation remains pinned to stable 1.8.2.

Human security audit, participant ETL pilot, authenticated Trino provenance,
competitor comparison and larger relational capacity remain open. Source-free
generation, bounded read-only database access and existing local transformation
approval rules remain in force. Release acceptance does not approve a dataset
or activate a new transformation extension.
