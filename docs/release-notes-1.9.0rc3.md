# 1.9.0rc3 release notes

English · [Русский](ru/release-notes-1.9.0rc3.md)

**Published candidate; public artifacts verified.** Stable 1.8.2 remains
recommended. Signed `v1.9.0rc3` identifies source
`2059d8a58045b148a0f4d2fc82295ffc83e44974`. See
[candidate status](1.9.0rc3-release-status.md) and
[release evidence](release-evidence-1.9.0rc3.md).

## Why RC3 is required

RC3 fixes `BLOCKED_STABLE-DOC-GUARD-1`, a release-validation defect: numeric
stable preparation failed when the verified stable recommendation correctly
stayed on 1.8.2. [PR #868](https://github.com/wa-pis/agent-paranoid-android/pull/868)
adds a strict unpublished-stable preparation branch without advancing public
pins. [PR #869](https://github.com/wa-pis/agent-paranoid-android/pull/869) closes
the independently identified equivalent-pin gap, covering normalized package
names, extras and compound exact requirements. Sixty new guard regressions
retain the earlier candidate, current-stable and wheel-metadata checks.

This changes release validation and therefore requires a new candidate and
fresh exact-source/artifact acceptance. Application runtime is RC2 except the
version. Dependencies, extras, lockfile resolution, workflows, schemas,
tracked fixtures and transformation activation are unchanged.

## Compatibility and evaluation

The [RC1 notes](release-notes-1.9.0rc1.md) retain the user-facing changes since
stable 1.8.2; [RC2 notes](release-notes-1.9.0rc2.md) describe the retained
refactoring/test composition. Follow the same
[migration guidance](release-notes-1.9.0rc1.md#migration-from-182); RC3 adds no
runtime migration step. Python 3.11 remains the minimum.

Exact-source technical AI review, five main workflows, strict documentation
and OpenSpec, local full release gates, actual Ubuntu distributions and 22
installed-artifact profiles passed. The release evidence retains the original
local worker-cleanup failure with its undetermined cause and the single
admitted successful unchanged retry. GitHub/PyPI bytes match signed acceptance;
three GHCR images passed
[public artifact verification](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53182286691).
Later documentation revisions require their own checks.

To evaluate the published candidate, use a separate environment and exact pin:

```bash
python3 -m pip install "agent-paranoid-android==1.9.0rc3"
test-data-agent doctor
```

Normal installation remains on stable 1.8.2. Candidate publication does not
authorize stable 1.9.0. Human security audit, participant ETL pilot,
authenticated Trino provenance, competitor comparison, broader refactoring and
larger relational capacity remain open. Source-free generation, bounded
read-only database access and existing local transformation approval rules
remain in force. Release acceptance does not approve a dataset or activate a
new transformation extension.
