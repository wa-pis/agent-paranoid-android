# 1.9.0rc2 release evidence

**Unpublished acceptance checklist.**
Prepared on 2026-12-30 for full RC2 qualification without publication. All final
RC2 source, gate, Ubuntu and installed-artifact results are pending. Stable
1.8.2 remains recommended. See [status](1.9.0rc2-release-status.md),
[release notes](release-notes-1.9.0rc2.md) and the
[release process](release.md#190rc2-unpublished-preparation).

## Source provenance and fixed scope

| Identity | Value |
| --- | --- |
| Published comparison baseline | Signed `v1.9.0rc1`, source `21e4b9c80f3ee7c5a439bc27222326569c457879` |
| Integrated preparation base | Main merge `f99231876089c4b24c5e58fefb0546b99d16731e`, [PR #845](https://github.com/wa-pis/agent-paranoid-android/pull/845) |
| Test-only repair | [PR #844](https://github.com/wa-pis/agent-paranoid-android/pull/844), head `cb746fd62342b6076d4f88b01841fb7bf0791282` |
| Earlier RC2 feature-head qualification | `b80c9a6c764e519943bdd6809d1364b4b505c12e`; excluded #845 and does not qualify the integrated candidate |
| Final frozen RC2 source and tree | Pending; preparation base is not the final candidate identity |
| Commit-derived `SOURCE_DATE_EPOCH` | Pending final frozen commit |

The #844 test delta is limited to the publication-documentation overlay fixture,
its activation-patch composition and the controlling-TTY quiet-startup
regression. The latter retains its shared 15-second deadline and existing
approval/privacy/receipt assertions while covering a 1.1-second startup delay.
The integrated scope also includes #845 and its PR #838/#839/#840 refactoring
stack: shared SQL configuration and aggregate normalization, detached value-free
error boundaries, per-entity capacity forecasts and relational capacity
preflight, with regression tests and the documentation-workflow classification
guard. Release-version and documentation metadata complete the preparation.
The [refactoring ledger](development/deep-refactor-original-targets.md) records
the increments; the broader numerical goals remain open.

Compare every hunk against `v1.9.0rc1`, identify the #844 test paths, #845
runtime/test/workflow scope and subsequent documentation history separately,
and review every included change at the final SHA. Dependency, container,
schema and public activation changes are outside this scope. The #845 runtime
must match reviewed main `f99231876089c4b24c5e58fefb0546b99d16731e` unless a
specific fix receives its own review. The [RC1 evidence](release-evidence-1.9.0rc1.md)
and earlier RC2 feature-head receipts remain historical; neither is final-main
qualification.

## Required exact-source acceptance

| Check | RC2 result |
| --- | --- |
| Independent complete-source and safety/policy review at the final SHA | Pending |
| Full `scripts/check_release.sh` and `mkdocs build --strict` at that SHA | Pending |
| Exact-source CI, Containers, Documentation and Security gates | Pending |
| Exact-source OpenSSF Scorecard result, recorded separately from the four manifest gates | Pending |
| Ubuntu no-publish full gate, reproducible wheel/sdist build and smoke checks | Pending |
| Ubuntu wheel/sdist filenames, sizes and SHA-256 digests | Pending |
| Independent artifact contents and source binding review | Pending |
| Isolated actual wheel/sdist installation matrix, optional extras and MCP profiles | Pending |
| Upgrade acceptance from official stable 1.8.2 artifacts | Pending |
| Final evidence review with retained failures and conditional skips | Pending |

Bind each result to the complete frozen commit, environment, command or workflow
run, actual artifact digest and outcome. Preserve unsuccessful attempts instead
of replacing their receipts with later successes. Package, MCP, upgrade and
platform profiles must describe the cells actually executed; one successful
installation or preflight does not prove the full matrix.

After freezing the candidate, keep gate logs, machine-readable results, artifact
hashes and independent acceptance receipts outside this source tree. Record the
final SHA and tree there; collecting results must not mutate the bytes under
qualification. Any later documentation update has its own revision and does
not inherit an earlier exact-source result.

## Publication boundary and remaining debt

This checklist authorizes no signed tag or publication. RC2 GitHub Release,
PyPI distributions, GHCR images, signed acceptance manifest and public-artifact
verification do not exist as completed results in this preparation. Their
future execution requires a separate publication decision. The stable catalog,
installation pins and default remain 1.8.2.

Human security audit, participant ETL pilot, authenticated Trino provenance,
competitor comparison and larger relational capacity remain open. Fictional
tests and technical AI review do not replace those tasks or authorize a dataset,
real-source access, local preservation consent or transformation activation.
