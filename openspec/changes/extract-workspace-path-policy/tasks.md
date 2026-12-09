# Tasks

## Investigation

- [x] Trace the current resolver owner, all 27 direct call sites and both runtime session-construction sites.
- [x] Read ADR-0003, workspace baseline and the documented composition exception.
- [x] Run existing fictional MCP/session/workflow/architecture/activation regressions: 121 passed on unchanged runtime.
- [x] Define explicit-root extraction, compatibility and safety acceptance boundaries.

## Implementation and review (not completed by this proposal)

- [x] Add direct fictional characterization for trusted versus requested session roots and helper flags/error compatibility: 10 tests passed on unchanged runtime.
- [ ] Extract the internal explicit-root helper and retain server wrappers/error identity.
- [ ] Update both private session composition sites and fictional callers without caller-supplied authority.
- [ ] Verify root confinement, refusal, no-overwrite/identity, expiry, no reconnect, receipt and cleanup behavior.
- [ ] Retain complete activation patch composition, discovery and public API contracts; keep unrelated budget coupling documented.
- [ ] Pass focused and full applicable gates, and independently review the exact final code/policy SHA before public delivery.
- [ ] Record evidence and update baseline only after the implementation is confirmed complete.
