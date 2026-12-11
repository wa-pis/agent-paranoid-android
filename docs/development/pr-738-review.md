# PR #738 review

Date: 2026-12-09. Reviewed head:
`8894b2324b85ff5152210953dca3f2653c6032b6`; base:
`13bafa3125aee338d7444124a23d297ea7bebbbe`.
Reviewer: Codex, the same assistant that prepared the changes. This is
AI-assisted self-review, not independent technical AI review or a human audit.

## Scope and method

The change adds a fictional three-table onboarding/SQLite rehearsal, bounded
experiment drivers, historical evidence and container system-package fixes.
Read the changed code and direct callers, shared bundle reader and generation
interfaces, benchmark process monitor, focused tests and documented limits.
Expected load is one local developer experiment, not a concurrent service.
No live database, production fixture or external provider is used.

- Checked decoded saved-row schema/relationship/business validation, four
  rolled-back invalid SQLite updates, fixed failure output and target closure.
- Checked explicit row/cell/output/time bounds, sampled-RSS limitations,
  process-group termination and scratch cleanup, within-engine determinism
  and retention of unsuccessful benchmark attempts.
- Checked source-hash provenance and historic measurement labels; historical
  reports do not measure main or the new candidate.
- Checked all three container targets share the fixed runtime base, including
  exact versions for all ten affected glibc/util-linux binaries.
- Checked source modules, dependencies and workflow permissions retain main
  parity; exceptions are the candidate version and reviewed system packages.
- Checked the two exact historical Gitleaks fingerprints: a file digest and
  intentionally fictional detector input; no scanner rule/path is disabled.

## Finding

**P2 — missing user-facing security entry** (`CHANGELOG.md`, Unreleased).
The PR updates glibc/util-linux for two CVEs but the changelog listed only the
example. Operators would miss the container security reason to upgrade. Add
the CVEs and affected shared runtime to the candidate Security section.
This is corrected in the 1.8.2rc1 preparation change.

No additional blocking executable defect was confirmed in the reviewed scope.
The PR head passed 51 checks with five conditional skips; CI URLs are in the
PR description. Those results do not qualify the later candidate commit.

## Release disposition

Suitable for candidate preparation after the changelog correction. The final
candidate still requires renewed exact-source gates and independent technical
AI review. Independent human security audit and participant pilot remain open.
Native security-scan target identity remains unresolved; no scan is claimed.
No release approval, signing, tag, publication or dataset authority is issued.
