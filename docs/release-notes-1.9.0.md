# 1.9.0 release notes — preparation

English · [Русский](ru/release-notes-1.9.0.md)

Stable 1.9.0 is being prepared; it is not published. Use verified stable 1.8.2
for the recommended installation. This version-only promotion selects the
publicly verified [1.9.0rc3](1.9.0rc3-release-status.md) runtime.

Compared with stable 1.8.2, the already accepted candidate line includes bounded
local PostgreSQL DDL and JSON Schema imports, exact-money onboarding repairs,
seed-aware identifier storage estimates and internal corrections documented in
the retained RC1–RC3 notes. Imports produce reviewable specifications and do
not execute SQL, access a database or generate data implicitly.

No new feature, dependency, public contract, refactoring or experimental
activation is added during stable promotion. Explicit seeds retain
reproducibility within the recorded package/dependency/locale/serializer
environment; cross-version byte identity is not promised. Review
[migration guidance](reference/generation-contract-migration.md) and the
[source/output contract](reference/source-output-matrix.md).

Fresh stable source/artifact acceptance is tracked in the
[checklist](release-evidence-1.9.0.md), separately from historical RC evidence.
Release, tag, PyPI, images and stable documentation require the later owner
publication decision and existing release gates.
