# Local verification: dataset normalization deadlines

Recorded 2026-12-16 (Europe/Samara). Freshly resolved/fetched default:
`origin/main` `31ed9b3595c7da1f8255b05acfc225af82bbdc38`. Candidate branch:
`codex/bound-normalization-deadlines`, at that HEAD with uncommitted changes,
zero ahead/behind divergence from fetched main and an unstaged index. The
previous 37-path candidate was preserved byte-for-byte in an isolated checkout;
its original checkout remains unchanged. Historical verification/review records
retain their original scope; they do not certify new shared-document/runtime
changes. This is local evidence, not remote CI or merged delivery.

## Reproduction and correction

Twenty-seven failing regressions were frozen and executed before runtime edits:
report, combined generated-validation and SQL consumers, each across tall,
wide and final-cell shapes and valid/mixed/negative modes with reports disabled.
Their original test body was reconstructed and hash-verified after extensions.
The old helper returned a converted view after controlled parser expiry, before
the outer check rejected the invocation. Twelve-cell cases performed twelve
parses, eleven late; final-cell cases returned after one expired parser. A
separate successful-parser probe performed `row.copy()` after expiry. Both old
and corrected public invocations reject: this is delayed cooperative refusal,
not a demonstrated successful public return, publication or policy bypass.

The helper now checks entry/completion, schema entity/field preparation and
supplied entity/row/cell traversal. Malformed, empty, nullable, native and
unknown-field continuations retain checkpoints. A check immediately after
parser/nullable processing rejects before converted-row copy or assignment,
even for the last cell or failed parser. Both production callers forward the
same invocation budget; an omitted internal budget creates one bounded default.
The fixed `validation normalization` stage contains no input values. No
native/business-rule work is charged or reset.

The authored pair passes **107 tests**, and the author's focused compatibility
set passes **178**. Coverage includes default/caller identity, preparation and
empty completion, tall/wide/final-cell expiry, real classification/continuation
paths, successful/failed parsers, nullable conversion, ordered structural errors,
input immutability and copy-on-write identity. Python/CSV/JSON/Parquet artifacts
retain shared normalization; actual temporary SQL and streaming atomic writers
leave no destination or staging result after expiry. Direct `generate_dataset`
and registered transformation mandatory checks do not call this helper; no
artificial transformation-normalization coverage is claimed.

## Executed local gates

Environment: CPython 3.14.2, frozen `uv.lock`, all/dev/docs installed offline.
There are no dependency, version or resource-ceiling changes.

- `PATH="$PWD/.venv/bin:$PATH" bash scripts/check_release.sh`: exit 0;
  **6,677 passed, 25 skipped**, **92.47% coverage**, above the 85% gate.
  Ruff, mypy (178 source files), compilation, dependency licenses/compatibility,
  direct safety boundaries, full coverage tests, operational budgets, both
  generated-schema freshness checks and quickstart smoke all passed.
- Representative operational phases: profile 0.408 seconds / 2,579,362 peak
  traced bytes; generate 0.338 seconds / 2,567,406 bytes; validate 0.229 seconds /
  305,640 bytes. All stay below 15 seconds / 256 MiB per phase; these finite
  local measurements do not certify capacity or peak RSS.
- Strict MkDocs: passed.
- Strict OpenSpec: **35 passed, zero failed**; 27 canonical specs and eight
  change entries including the template. Existing informational notes are not
  failed checks.
- Documentation/inventory suites: **66 passed**; Git whitespace check passed.

Runtime and test files were frozen before the complete gate. Final local
verification/review records, task checkboxes, ledger results and inventory are
subsequent bookkeeping, checked separately with the affected documentation,
strict MkDocs, strict OpenSpec and Git whitespace checks.

## Independent review and inheritance

The separate read-only reviewer authored none of the new runtime, tests,
proposal or docs. Its **273 focused tests** and Ruff pass. Independent proofs
compare **730 normalization cases**, **36 report pairs**, **36 combined pairs**,
**36 SQL byte pairs** and **36 seeded report pairs** with no mismatch in results,
ordered errors, identity, immutability or rule counters. Fifty-four old/new
expiry runs and separate post-parser probes confirm the earlier helper refusal.
Five actual publication pairs (ordinary CSV/JSON/SQL/Parquet and real one-worker
streaming CSV) have identical artifacts; ten corresponding expiry runs leave
no destination or staging files and retain existing exception boundaries.

A delegated integrity audit verifies the prior 37-path checkout remains intact;
six archived schema originals, fourteen retained patches, seven prior privacy
records, all 186 earlier active-change files and six prior inventory entries
retain their contents. Only the declared normalization delta and additive
shared documentation are new. See [independent review](independent-review.md)
and its [full-file manifest](reviewed-files.json) for exact scope and byte
bindings. Temporary scripts/logs stay under
`/private/tmp/apa-normalization-independent-20261216/`; the parent full-gate log
is `/private/tmp/apa-normalization-local-20261216/full-project-gate.log`.
The reviewer inspected that log; it does not claim independent execution of
the complete parent gate.

## Delivery boundary

The normalization change stays active: commit, push, remote CI, reviewed merged
delivery and later archival remain pending. The prior privacy correction is
also still local. Existing merged schema evidence certifies its own historical
source, not these new candidates. All tests/probes use finite fictional data
and temporary destinations; no live database, external provider, operational
approval/receipt issuance or real data was used. No new source access, source-row
reuse, activation, registration, resource ceiling, version or release is added.
Spec/profile scans and hard CPU/RSS interruption remain outside this correction.
