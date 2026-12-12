# Tasks

- [x] Trace public parser composition, fixed transformation diagnostics, presenter ownership and existing guards on fetched main.
- [x] Reproduce accepted abbreviated runtime flags reflecting a fictional rejected argument and selecting the wrong error format using parser-only calls.
- [x] Add the scoped transformation delta, matching baseline requirement, CLI reference note and source-bound investigation checkpoint.
- [x] Correct early runtime-flag routing while preserving accepted unambiguous abbreviations and existing command/alias behavior.
- [x] Add failing-before-fix public-parser regressions for value-free transformation rejection and requested JSON diagnostics without invoking source, approval or execution handlers.
- [x] Complete applicable focused parser/presenter/dispatch, public-contract, documentation, inventory and OpenSpec checks; record exact-source results.
- [ ] Complete independent review of the exact final SHA and remote CI.
- [ ] Complete delivery after review and checks; retain draft status and await separate user merge authorization.

## Investigation evidence

Fetched main: `03763875c7754a0a974dc717f196297da2d58bf8`. The investigation ran
against `8252b4ed806e2dc847f4609ca53f75d062bc7030`, whose CLI modules match that
main. `build_parser(...).parse_args(...)` accepted valid requests with exact
flags and root `--deb` / `--js`; malformed caps under the abbreviated prefixes
reflected a fictional marker. Exact flags retained the fixed diagnostic, and
exact `--json` retained JSON output. No handler or issuer ran. All six requested
fresh-process component import orders and 31 existing focused tests passed.
The public parser matched its fixture: 30 canonical commands and two aliases.

Those observations precede this correction. Final source SHA, new regression
results, applicable checks, independent review and CI belong to its own draft PR.

## Implementation validation checkpoint

Focused parser/presenter/CLI/application/command checks: 141 passed.
Documentation, activation-contract and inventory checks: 83 passed. Ruff on
`src` and `tests`, mypy (177 files), compileall, strict MkDocs and strict OpenSpec
validation passed. This checkpoint does not claim a final full-suite result or exact-SHA
approval. The draft PR records final validation, independent review and remote
CI separately; merging still requires user authorization.
