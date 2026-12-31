# 1.9.0rc2 release notes

English · [Русский](ru/release-notes-1.9.0rc2.md)

**Published candidate; public artifacts verified.** Stable 1.8.2 remains
recommended. Published on 2026-12-31 from signed `v1.9.0rc2`, source
`7cc406b3481a0d0dc915b5b1aecd23410db7321d`. See
[candidate status](1.9.0rc2-release-status.md) and
[release evidence](release-evidence-1.9.0rc2.md).

## Why RC2 is required

RC2 builds on published `v1.9.0rc1` at
`21e4b9c80f3ee7c5a439bc27222326569c457879` and includes the internal refactoring
integrated in [PR #845](https://github.com/wa-pis/agent-paranoid-android/pull/845),
main `f99231876089c4b24c5e58fefb0546b99d16731e`. This includes the work developed
in PRs #838, #839 and #840. Three test-only repairs in
[PR #844](https://github.com/wa-pis/agent-paranoid-android/pull/844) restore
historical activation-patch composition after publication wording changed and
cover quiet controlling-TTY process startup within the existing deadline.
Runtime and test changes are outside the version/documentation-only stable-promotion
exception, so this composition requires a new candidate and full acceptance.

The bounded refactoring shares SQL configuration parsing and aggregate
normalization, consolidates detached value-free error boundaries and gives
per-entity capacity forecasts and relational capacity preflight explicit owners.
Its implementation and measurements are recorded in the
[refactoring ledger](development/deep-refactor-original-targets.md), rather than
treated as new user features or completion of the broader program.

The #844 publication-documentation overlay, its test composition and the
TTY-startup regression retain the 15-second shared deadline and existing safety
assertions. The preparation also includes #845's documentation-workflow
classification guard and release-version/docs metadata. Public APIs, artifact
contracts, dependency ranges and transformation activation are retained.

## Compatibility and migration

The [RC1 release notes](release-notes-1.9.0rc1.md) retain the user-facing changes
since stable 1.8.2, including bounded DDL/JSON Schema import, identifier forecasts
and exact-money example corrections. Follow the same
[migration guidance](release-notes-1.9.0rc1.md#migration-from-182); RC2 adds no
runtime migration step. Python 3.11 remains the minimum, and dependency ranges,
extras and locked versions are unchanged.

Exact-source source/policy review, five main workflows, full local release and
strict documentation gates, Ubuntu no-publish builds and the 22-profile actual
installed-artifact matrix passed. GitHub/PyPI distributions match signed
acceptance; the three GHCR indexes passed
[public artifact verification](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52915732559).
These public checks are separate from pre-publication qualification and from
verification of later documentation revisions.

To evaluate RC2, use a separate environment and the exact pin:

```bash
python3 -m pip install "agent-paranoid-android==1.9.0rc2"
test-data-agent doctor
```

Normal installation remains pinned to stable 1.8.2. Earlier RC2 qualification at
`b80c9a6c764e519943bdd6809d1364b4b505c12e` excluded #845 and remains historical;
neither it nor RC1 results is relabelled as acceptance of this changed source.

Human security audit, participant ETL pilot, authenticated Trino provenance,
competitor comparison and larger relational capacity remain open. Source-free
generation, bounded read-only database access and existing local transformation
approval rules remain in force. Release acceptance does not approve a dataset
or activate a new transformation extension.
