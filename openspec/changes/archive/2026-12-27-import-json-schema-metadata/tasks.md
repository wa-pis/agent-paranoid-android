# Tasks: import-json-schema-metadata

## Local Proposal

- [x] Inventory existing importer-related proposals and component owners.
- [x] Draft the bounded subset, refusal, privacy and resource contract.
- [x] Record a proposed capability delta without changing accepted baseline.
- [x] Validate proposal structure and local links; record actual results below.
- [x] Complete independent technical review and resolve concrete findings.

## Before Implementation

- [x] Obtain owner scope acceptance in this conversation for private
  implementation of the required, non-nullable subset. This authorizes no
  public consumer, publication, dataset approval or release.
- [x] Confirm decoder reuse, duplicate-key/token/depth admission and typed
  result ownership without adding a general schema framework.
- [x] Implement the pure mapper with existing FieldSpec/distributions/rules,
  shared safety and one explicit inherited budget; do not register consumers.
- [x] Add independent output-conformance, null/empty-string refusal for each
  admitted scalar, nullable-declaration refusal and tampered-boundary regressions,
  not only snapshots of the mapper's own output.
- [x] Add no-I/O/no-generation, privacy/literal-redaction, unsupported-input,
  malformed/duplicate and byte/depth/node/field/string/deadline tests.
- [x] Run focused adapter/model/rules/safety tests, Ruff, mypy and compilation;
  obtain independent review of the actual local implementation files.

## CLI Consumer Design

- [x] Inventory existing capture, alias checks, serialization, CLI dispatch and
  atomic no-overwrite publication; distinguish guarantees from missing capture.
- [x] Propose one JSON-only local `import-json-schema` command with explicit
  entity/count/seed, fixed summaries and no overwrite or automatic generation.
- [x] Independently review and resolve the design, including failure/race gates.

## Before Consumer Implementation And Public Delivery

- [x] Obtain owner acceptance of the CLI contract and bounded staging guard
  for local implementation; no commit, push or release is authorized.
- [x] Implement bounded stable no-follow capture and the small I/O composition,
  retaining the original budget and sanitizing expected/unexpected CLI errors.
- [x] Close the identified staged-entry substitution/cleanup gap with targeted
  tests and a bounded guard before consumer registration; retain existing
  writer interfaces and test their consumers if the shared helper changes.
- [x] Add successful round-trip/seeded conformance and negative file/race/
  cancellation/deadline tests described in the CLI acceptance section.
- [x] Update CLI registration/help/completion, EN/RU docs and public contract
  fixtures together with the reviewed implementation; no Python/MCP export.
- [x] Test input preservation, no-overwrite publication and value-free errors.
- [ ] Run applicable full CI/coverage and release gates; record exact revision
  and artifact evidence without claiming pilot or human-review completion.
- [ ] Reconcile the complete accepted baseline before archiving this change.

## Verification

On 2026-12-27, strict noninteractive OpenSpec validation passed with no issues;
`tests/test_openspec_inventory.py` passed (3 tests). All 7 local Markdown links
across the 4 proposal files resolved. These are documentation/inventory checks,
not importer or output-conformance tests.

Independent review identified one semantic mismatch: existing nullable
validation accepts empty strings as null, bypassing scalar type/length and
numeric-rule checks. The proposal was narrowed to required, non-nullable scalars;
null/type unions are refused. Future acceptance cases explicitly cover both
null and empty strings for each admitted scalar. Independent read-only resolution
review confirmed the finding closed and no further concrete findings.

The proposal-only phase changed no runtime and claimed no importer tests.

After the owner's instruction to proceed, private implementation was completed:

- `tests/test_json_schema_import.py`: 224 passed. Cases cover independently
  checked generated rows/repeatability, type-correct out-of-range tampering,
  null/empty/missing values, unsupported declarations, sanitized errors,
  duplicate/escaped keys, invalid UTF-8/JSON, byte/depth/token/node/property/name
  limits, inherited limits, no I/O/provider/database/generation during import,
  and original deadlines through final safety and rule checks.
- Focused existing DatasetSpec, safety, safety-deadline, rule-contract-order,
  generation-hardening, architecture, public-contract-fixture and OpenSpec
  inventory suites: 206 passed.
- Ruff, strict mypy on both new source files and compilation passed. Final
  strict MkDocs and strict OpenSpec validation passed; local links and whitespace
  were checked separately, including the untracked files.
- Independent implementation review confirmed strict conformance of another
  100 fictional generated rows and deterministic candidate mapping. It found
  one invalid caller-limit-object refusal gap; the check was fixed before
  attribute access and independently verified, with regression cases added.
  No remaining concrete runtime findings.

Reviewed source SHA256 values (local files, not a commit or activation review):

- `_json_schema.py`: `e580b26ae58aaa38c29e652f9fc39f77f621e71d5633a04fb116ceca7bfe7b68`
- `_json_schema_decode.py`: `c2238840a60a74c3e183da8cd5f2145d60b705a5487f499fb199b67d46d0e025`

At that private implementation checkpoint, no dependency, public export,
accepted baseline or consumer registration changed. File capture/publication
and a supported consumer were still future work. The later local CLI iteration
below implements those parts; full delivery/release gates remain unchecked.
No commit, push or publication was performed.

### CLI Design Iteration

This section records the historical design-only checkpoint before the owner
authorized local consumer implementation.

The remote default was resolved and fetched again as `main` at
`6ec9ddbf60aa9d226203f81d4cf243665301e787`. Current branch is
`codex/propose-json-schema-import` on that same HEAD, ahead/behind 0/0. The eight
existing modified/new files from private implementation were retained; this
iteration edits only this change's Markdown documents. Original checkout and
the measurement/PR814 worktrees remain separate.

The design reuses no-follow regular-file access, distinct-path checks and the
existing spec writer with explicit `overwrite=False`. A new bounded stable
binary capture loop remains future work; neither `read_limited_text` nor
`open_regular_file` alone satisfies all byte/deadline/stability guarantees.
The JSON-only, no-overwrite CLI contract and its acceptance cases are proposed,
not an implemented feature. Independent review identified an overstatement of
the existing writer's staging replacement protection. The design now limits
reuse claims to its actual rollback identity checks and explicitly gates future
registration on targeted staged-entry substitution/cleanup evidence and a small
guard. No shared writer or runtime change was made. Independent read-only
resolution review confirmed the finding closed and no remaining concrete design
findings. Strict OpenSpec validation passed without issues; all 7 local Markdown
links resolved, whitespace checks passed, and both reviewed private source
SHA256 values above remained unchanged. No runtime/consumer tests, CI or MkDocs
build have been repeated or claimed for this OpenSpec-only design step.

### Local CLI Implementation

The owner subsequently authorized local implementation of that CLI contract
and the bounded staging guard. The remote default was resolved and fetched as
`main` at `6ec9ddbf60aa9d226203f81d4cf243665301e787`; the feature branch was
on the same HEAD, ahead/behind 0/0, with the prior private implementation
preserved. No commit, push, dependency change or release was authorized.

The local candidate now includes `import-json-schema`, bounded stable binary
capture, a single inherited budget, JSON-only no-overwrite publication and
sanitized human/JSON errors. JSON presentation stays within the command's
sanitized boundary. The shared writer pins the staged descriptor and checks
staged/published identities and content version; cleanup preserves a substituted
entry. This bounded guard is not a universal filesystem transaction or an
atomic compare-and-unlink guarantee. Rollback-backup cleanup is unchanged.

Verification of this iteration:

- The new CLI suite covers round-trip/repeatability, explicit separate
  generation, bounded reads and late deadlines, capture mutation, aliases,
  links/FIFOs, publication races, input preservation, replaced staging entries,
  rollback, fixed error messages, JSON envelopes and portable Python 3.11
  resolution-error classification. Final focused results are recorded below.
- Shared path-policy tests passed (47 cases); existing CLI/parser, contract
  and architecture checks passed (233 cases).
- The broad non-integration run completed with 7,684 passed, 24 skipped,
  10 deselected and 13 failures. Three documentation/inventory expectations
  and two activation-patch composition cases needed candidate fixture updates;
  focused rechecks cover those changes. The other eight failures were caused
  by restricted controlling-TTY access, reproduced on the clean fetched
  baseline. The exact eight tests passed with that restriction removed, using
  only their existing fictional temporary fixtures. This is not a claim that
  the original broad run passed, or approval of any real dataset.
- Historical activation patches remain byte-unchanged. A separate final
  seven-target candidate overlay preserves both strict composition tests;
  both passed after the fixture update.
- Ruff, strict mypy and strict MkDocs passed during implementation. The final
  documentation/inventory validation is recorded below.
- Independent read-only runtime review found wrapped-filesystem error
  classification and post-publication JSON presentation gaps. Both were fixed
  and independently verified, including narrow Python 3.11 symlink-cycle
  classification. The reviewer ran 39 focused cases and additional ENOSPC
  rollback probes, with no remaining confirmed runtime finding.

The accepted baseline is not amended or archived; the candidate is not in
published stable 1.8.2. There is no new Python/MCP export or automatic generation.
Original checkout, measurement worktree and draft PR814 remain separate.

Final focused run: 387 passed (110 CLI, 224 private importer, 47 shared path
policy, three OpenSpec inventory and three previously failing documentation
cases). Ruff, strict mypy on all seven changed/new runtime source files,
compilation, strict MkDocs and strict OpenSpec validation passed. All seven
local OpenSpec links resolved; tracked/untracked whitespace checks passed.
The seven-target activation overlay exactly matches the current candidate
diff. Both private importer hashes above remain unchanged.

Final local runtime file SHA256 values supplement those private mapper hashes;
these identify reviewed files, not a commit, release or dataset approval:

- `io/_json_schema_import.py`: `c9c6515c06cbf2844a02920748e2efede2c55326817f587629dd7a26b0ea3cf0`
- `io/path_policy.py`: `64adc63ae6fcb4d806c91cd4119a5993bc71f78a3a935b440823dcdce5b43193`
- `cli.py`: `e63407fcd8226e3d8ebd57629d90e00b9da48a9acf0fcf269b6ce279427a6355`
- `cli_commands.py`: `d983ce2e3891323e48877c1fb821e373ab4f8342138b9d1d1b64c398c46ed537`
- `cli_parser.py`: `41ca1fb34938e1d048973173e45928bd332459f1653a2a64cbc2a8fafb9cbf38`

Final independent documentation review found no concrete remaining issue:
historical phases, unreleased scope and outstanding delivery gates are
consistent; runtime hashes match. The generated inventory contains 20 completed
tasks and two open gates. Baseline amendment and archive remain absent.

### Draft PR Preparation

The owner subsequently authorized committing the importer and staging guard,
pushing this branch, creating a draft PR and resolving CI findings. This does
not authorize a merge, release, dataset approval or baseline/archive completion.
The authoritative remote default was resolved and fetched as `main`, still
`6ec9ddbf60aa9d226203f81d4cf243665301e787`. The feature HEAD matched it, with
ahead/behind 0/0 and all prior local changes retained. No upstream integration
or dependency change was needed. Unreleased changelog entries now cover the new
CLI workflow and the bounded shared-writer protection.

Read-only publication preflight found the missing changelog entries; these
were added along with a development-only README pointer. A stale mapper
module docstring was corrected without executable changes; its current SHA256
is `4ccc225190f840a4d7f75a5288e8e1af287e4280404515d1c3854529428b6c38`.
Earlier hashes remain historical local review checkpoints. The preflight found
no additional runtime or Python 3.11–3.15 compatibility finding.

The full local `scripts/check_release.sh` completed successfully: 7,728 passed,
34 skipped, 92.87% coverage against the 85% gate, plus 28 direct-API boundary
cases, whole-tree lint/types/compilation, license/compatibility, operational
budgets, schema freshness and fictional quickstart checks. No live database
tests were enabled locally.

The first draft-PR documentation job caught the new README paragraph exceeding
its existing 140-line limit. The pointer was condensed into an explicitly
unreleased-only source-table row, preserving the limit and existing content.
Independent review confirmed the correction without weakening tests. The
post-correction documentation run passed 224 cases and encountered one local
temporary-directory cleanup error; the exact failing case and README test both
passed on isolated rerun. Remote CI is still a separate pending gate here.

### Independent PR815 Review And Corrections

The owner authorized independent review, fixes and merge after all checks.
The remote default was resolved/fetched as `main` at
`6ec9ddbf60aa9d226203f81d4cf243665301e787`; the clean feature HEAD was
`6b879c0e2271328953f2c1a7a4d35b16d08218dd`, ahead/behind 3/0. Three independent
read-only reviewers covered mapper/CLI semantics, shared writer behavior and
documentation/contract/packaging compatibility. The reviewed SHA had 51 successful
CI checks and five conditional publication/release skips.

Two P2 findings were confirmed and corrected:

- The new staged-descriptor `fstat` ran before cleanup protection. Setup now
  always closes the descriptor; known-owned staging is cleaned after `fdopen`
  failure, while a name without captured identity is retained safely. Four
  fault cases cover both setup calls with and without a competing replacement;
  independent probes and reruns confirm closure of the descriptor-leak finding.
- Import documents implied stricter scalar validation than DatasetSpec actually
  provides. Generation-constraint translation and ordinary DatasetSpec scalar
  conversions are now explicit in CLI help/output, EN/RU docs and the proposed
  contract. Boolean/integer candidates expose `datasetspec_scalar_coercion` in
  their value-free import summary; string-only candidates omit it. Thirteen
  regression cases cover assumption membership, boolean/integer conversions,
  integral-float refusal and retained integer bounds. Existing null/empty/missing
  cases now use matching row counts and a valid control row, so unrelated row
  count failure cannot mask their assertions. Shared validators/models/safety
  remain unchanged; generated values retain their independently checked types.

The initial focused correction run passed 398 tests, Ruff and strict mypy on
four changed runtime modules. Independent resolution review and final CI results
are recorded in the PR before merge. This work does not complete baseline/archive
or product-release acceptance.

Final focused premerge checks passed 707 cases across importer/CLI/path policy,
existing publication-budget/writer consumers, parser/contracts, activation
composition and documentation/inventory. Whole-tree Ruff, configured mypy,
compilation, strict MkDocs and strict OpenSpec validation passed. The candidate
activation overlay matches all seven current target diffs exactly; historical
patches, core models/validators, dependency locks and accepted baseline are unchanged.

Independent resolution review closed both P2 findings on the actual fixes.
The writer reviewer independently reran all four setup-failure cases; the
semantic reviewer independently reran 347 importer/CLI cases and checked the
corrected EN/RU and OpenSpec contract. No remaining concrete finding was reported.
Raw JSON Schema instance validation remains explicitly unsupported rather than
being added through a change to shared DatasetSpec behavior.
