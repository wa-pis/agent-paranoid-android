# Tasks

- [x] Inventory callers and retained deadline semantics.
- [x] Inject a fresh context-manager factory into each session work operation.
- [x] Update both composition sites and fictional/tooling constructors.
- [x] Verify request switching, full lifecycle, contracts and historical overlays.
- [x] Complete applicable full gates and independent exact-SHA review.

## Evidence

Full suite: 6329 passed, 25 skipped, coverage 92.28% (85% gate), Python 3.13.
Ruff, mypy, strict MkDocs, all 36 OpenSpec validations, compileall and gitleaks
passed. Independent agent technical/safety review approved runtime/policy SHA
`02d10ec57d39594751169da52b8d77f57fdfa46d`: 118 focused tests; 80 MCP/docs
checks (6 skips); 51 budget/regression tests (2 skips). Subsequent main integration
changed ancestry only, with identical tree. No human acceptance, dataset approval,
live source access or release is asserted. Final delivery SHA and CI are recorded
in the implementation PR; archival waits for merge/baseline reconciliation.
