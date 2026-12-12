# Tasks

- [x] Trace the deferred scalable/workflow imports and existing publication/budget regressions on fetched main.
- [x] Reproduce the no-overwrite post-rename fsync failure with bounded fictional output; confirm ordinary-workflow, overwrite and completed-progress controls.
- [x] Add the scoped dataset-capacity delta, matching baseline requirement and usage/investigation documentation.
- [x] Implement identity-limited cleanup around the failed no-overwrite publication call only.
- [x] Add failing-before-fix regressions for owned output cleanup and retry, replacement directory/symlink preservation, overwrite rollback and post-commit callback behavior.
- [x] Run applicable focused generation/publication/budget, contract, documentation and OpenSpec checks; record source-bound results.
- [ ] Deliver the candidate only after applicable full checks, independent exact-head review, remote CI and separate maintainer merge authorization.

## Investigation evidence

Fetched main: `03763875c7754a0a974dc717f196297da2d58bf8`. The investigation ran
against source-bound HEAD `2e660b21bdd00117da2cfc49c8af42231315569c`, whose runtime
modules match that main. Fixture: three fictional JSON rows, seed 12, one worker,
batch size two, bounded temporary output. Actual rename followed by injected
parent-directory fsync failure left a new scalable bundle and blocked retry;
the ordinary workflow removed its owned output. Overwrite restored the existing
fictional marker. A completed-progress callback failure retained the newly
committed output in both overwrite modes. Both requested fresh-process import
orders and eight existing focused regressions passed before implementation.

Implementation checks: six owned-cleanup cases failed against the original code
and all 16 publication regressions passed after the correction. The focused
generation/publication/budget, contract, documentation, inventory and complete
activation-overlay checks passed 238 tests with one existing conditional skip.
Ruff, focused mypy, strict MkDocs and all 37 OpenSpec validations passed.

The first full run at `571e2183c4a352788f41ef36cdbc476599810959` had
6342 passed, 16 failed and 25 skipped (92.29% coverage). All 16 new cases stopped
at the existing worker-memory admission before reaching publication because
macOS retained the full test process's earlier RSS high-water. This is not a
passing full-suite result. The publication fixture now uses the same finite
4 GiB policy as the existing linked-engine fixture, still generating only three
rows with one worker. Production/default limits are unchanged; final full-suite
results belong to the implementation PR.

These are investigation and local results, not final delivery gates. Final source
SHA, regression results, independent review and remote CI are recorded in the
implementation PR. No live database, provider, source rows, real destination,
dataset approval or production/default resource-limit increase was used.
This change remains active until reviewed delivery and baseline reconciliation.
