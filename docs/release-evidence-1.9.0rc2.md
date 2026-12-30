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
| Accepted runtime baseline | Signed `v1.9.0rc1`, source `21e4b9c80f3ee7c5a439bc27222326569c457879` |
| Preparation base | Main merge `4816f84cc640f3963cbe27a6c036fa33f5cde3a4` |
| Test-only repair | [PR #844](https://github.com/wa-pis/agent-paranoid-android/pull/844), head `cb746fd62342b6076d4f88b01841fb7bf0791282` |
| Final frozen RC2 source and tree | Pending; preparation base is not the final candidate identity |
| Commit-derived `SOURCE_DATE_EPOCH` | Pending final frozen commit |

The test delta is limited to the publication-documentation overlay fixture,
its activation-patch composition and the controlling-TTY quiet-startup
regression. The latter retains its shared 15-second deadline and existing
approval/privacy/receipt assertions while covering a 1.1-second startup delay.
Release-version and documentation metadata are the remaining permitted changes.
There is no runtime change from accepted RC1; PRs #838, #839 and #840 are excluded.

Compare every hunk against `v1.9.0rc1`, identify the three test paths separately
from subsequent documentation history, and reject any additional runtime,
dependency, workflow, container, schema or activation change. The
[RC1 evidence](release-evidence-1.9.0rc1.md) remains historical and is not new RC2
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
