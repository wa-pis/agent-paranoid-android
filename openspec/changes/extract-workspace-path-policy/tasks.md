# Tasks

## Investigation

- [x] Trace the current resolver owner, all 27 direct call sites and both runtime session-construction sites.
- [x] Read ADR-0003, workspace baseline and the documented composition exception.
- [x] Run existing fictional MCP/session/workflow/architecture/activation regressions: 121 passed on unchanged runtime.
- [x] Define explicit-root extraction, compatibility and safety acceptance boundaries.

## Implementation and review

- [x] Add direct fictional characterization for trusted versus requested session roots and helper flags/error compatibility: 10 tests passed on unchanged runtime.
- [x] Extract the internal explicit-root helper and retain server wrappers/error identity.
- [x] Update both private session composition sites and fictional callers without caller-supplied authority.
- [x] Verify root confinement, refusal, no-overwrite/identity, expiry, no reconnect, receipt and cleanup behavior.
- [x] Retain complete activation patch composition, discovery and public API contracts; keep unrelated budget coupling documented.
- [x] Pass focused and full applicable gates, and independently review the exact final code/policy SHA before public delivery.
- [x] Update the matching internal baseline and ownership documentation.
- [x] Record final full-suite and independent exact-SHA review evidence before delivery.

## Evidence

Corrected runtime/policy SHA `d6fe9b97bee6b65f12dff4c78921b91ff063770f` received
independent technical/safety approval after fixing a rejected initial candidate.
Local full suite: 6327 passed, 25 skipped; coverage 92.29% (85% gate).
Focused tests: 123 passed. The independent reviewer additionally ran 113 focused
and 59 contract/MCP tests (6 conditional skips). Ruff, mypy, strict MkDocs, all
35 OpenSpec validations, compileall, diff checks and committed-range gitleaks
passed. No live sources, production data or real approvals were used.
The implementation PR records the exact final delivery SHA and CI separately;
this active change stays unarchived until merge/baseline reconciliation.
