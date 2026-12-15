# Local verification, 2026-12-15

Base: fetched `origin/main`, `6b20ab6c1efe5fac495e15262673e87275086e1b`. Implementation remains uncommitted in `codex/refactor-application-boundaries`, retaining a separate copy of the previously reviewed local shrink patch. The original owner checkout and shrink checkout are unchanged.

## Combined local checks

On CPython 3.14.2, `scripts/check_release.sh` completed successfully: **6468 passed, 25 skipped**, coverage **92.43%**. Ruff, mypy (178 source files), compile, dependency/license compatibility, direct safety tests, resource budgets, unchanged schema freshness and quickstart all passed. `uv lock --check --offline`, strict MkDocs and all **35** strict OpenSpec items passed. No dependency, version, golden fixture, schema, registration or workflow definition changed.

The first combined run had **6467 passed, 25 skipped, one failure**: the strict documentation-build test encountered four links outside the published docs root. The same issue was seen by standalone MkDocs. Those links were corrected to pinned source links or a plain local proposal path; the full run above then passed. No runtime change followed the successful code/test snapshot review.

Source-tree SHA-256 from `scripts/inventory_imports.py`: `dd5781c8bab31542f720dc397cc92a0c536573a8796f8c319244115b2a11e49f`. Its 176 modules, 961 eager / 133 deferred / 14 typing edges and zero eager cyclic components match the prior local topology; eight deferred components remain. This source digest is not a commit SHA or a public activation approval.

## Independent review and equivalence

Different agents reviewed slices they did not author. CLI/rules/GigaChat review: 3000 rule combinations, 1080 full-client comparisons and seven active-context cases, without remaining mismatches. The reviewer found a new GigaChat body-rejection context-suppression regression; the old `_reject_response` path was restored, active-context regressions added and the fix independently confirmed. All 16 CLI command branches and shared preflight remain structurally equivalent. Six reviewed source/test files have digest `b669926d5c4ea29f9f19dacd7f5433c408d835b750ed37699ca9c629efb01279`.

Independent workflow/P0 review: 12864 old/new preparation cases with caller immutability and zero mismatches; 69 focused tests; public signature, preflight and execution/publication tail equivalence; nine archived originals and fourteen retained activation patches matched fetched Git bytes; complete baseline requirements/scenarios and delivery ancestry were verified. The author's separate 6000-case preparation comparison also had zero mismatches.

A third scope/docs review confirmed all 35 existing transformation test anchors at the pinned base, correctly open future implementation gates and no policy/activation expansion. Own-code review was excluded from each independent scope. Final documentation/task bookkeeping is checked separately after the successful full run; code and test bytes remain the reviewed ones.

## Limits and remaining work

These are finite local fictional/offline checks and AI technical reviews. No live database/provider, new human acceptance, multi-version/platform matrix, remote CI, commit, push, PR, merge, release, dataset approval or receipt issuance is claimed. The remote-CI/delivery task remains open. Late transformation decomposition is a separate proposal-only change; its implementation and safety evidence are not completed here.
