# Local verification: generated-row privacy deadlines

Recorded 2026-12-16 (Europe/Samara). Source: freshly fetched default `origin/main`,
`31ed9b3595c7da1f8255b05acfc225af82bbdc38`. Candidate branch:
`codex/archive-schema-deadline-debt`, at that HEAD with uncommitted local changes.
This record claims neither remote CI nor merged delivery.

## Reproduction and bounded correction

Six public-path regressions were frozen and executed before runtime edits;
all six failed on the exact source. They expire a controlled one-second budget
inside mandatory field-policy preparation, with tall/wide datasets and each of
valid, mixed and negative generation while optional reports are disabled.
The original helper continued work after expiry; mixed/negative runs returned.
Separate independent probes reproduce mixed generation returning six rows after
twelve detector calls, eleven late, and negative generation returning after
twelve field-policy preparations, eleven late. Negative null values do not
invoke the detector. Valid mode rejects later at the schema boundary. Privacy
classification still runs: this is missing cooperative time enforcement, not a
content-policy bypass.

The helper now checks entry/completion, entity/field-policy preparation,
row/cell traversal and every early failure return, including nullable, native
numeric, numeric-text, identifier and DECIMAL continuation paths. Its three
callers forward the original budget; omitted internal budgets create one bounded
default. The fixed diagnostic stage contains no input values. The checks do
not charge or reset native/business-rule work or change ample-budget privacy
policy, error order, seeded output or caller objects.

The two budget test files pass **85 tests** together. They cover caller/default
identity, expired entry, preparation/completion, malformed and empty inputs,
continuations, early privacy failures, reports, SQL publication and all four
fictional transformation formats in single/shared-batch execution. The existing
once-only validation test now also asserts exact caller-budget identity. The
broader root focused set passes **177 tests**. An intermediate broader run had
one stale assertion expecting no privacy-call keywords; it was corrected before
the final focused/full gates. The six original public regressions now pass.

## Executed local gates

Environment: CPython 3.14.2, frozen `uv.lock`, all/dev/docs installed offline;
no dependency or version changes.

- `PATH="$PWD/.venv/bin:$PATH" bash scripts/check_release.sh`: exit 0;
  **6,603 passed, 25 skipped**, **92.46% coverage** (85% minimum).
  Ruff, mypy (178 source files), compilation, dependency licenses/compatibility,
  direct safety boundaries, full tests, operational budgets, both generated
  schema freshness checks and quickstart smoke all passed.
- Representative operational phases: profile 0.391 seconds / 2,579,468 peak
  traced bytes; generate 0.328 seconds / 2,567,430 bytes; validate 0.215 seconds /
  305,640 bytes. All stay below 15 seconds / 256 MiB per phase; these finite
  local measurements do not certify capacity or peak RSS.
- Strict MkDocs: passed.
- Strict OpenSpec validation: **34 passed, zero failed**; 27 canonical specs
  and seven change entries including the template. Existing informational
  template/length notes are not failed gates.

Runtime and test files were frozen before the complete gate. Final local
verification/review records, task checkboxes and inventory are subsequent
bookkeeping, checked separately with the affected documentation/inventory,
strict documentation, OpenSpec and Git whitespace checks.

## Independent review and delivery boundary

The separate read-only reviewer authored none of the privacy implementation,
tests or proposal. It passed **216 focused tests**, independently reproduced
old/new expiry behavior and found zero differences in **2,324 privacy cases**,
**60 seeded dataset pairs**, **60 report pairs** and **20 SQL byte pairs**.
Eight ample transformation pairs preserve results/work across all four fictional
formats; sixteen old/new expiry runs verify earlier nested rejection, exact
caller budgets, sanitized detached errors and no publication artifacts. See
[independent review](independent-review.md) and its full-file
[hash manifest](reviewed-files.json) for scope and byte bindings. Temporary
proof scripts and raw logs remain under
`/private/tmp/apa-privacy-deadline-independent-20261216/`; the parent full-gate log
is `/private/tmp/apa-schema-archive-privacy-local-20261216/full-project-gate.log`.
The schema archival has a separate independent audit.

The privacy change remains active: commit, push, remote CI, reviewed merged
delivery and later archival are pending. Historical PR #758 checks certify the
separate delivered schema correction, not this new local candidate. All inputs
are fictional and outputs confined to temporary tests. No live database,
provider, operational approval/receipt issuance or real data was used.
Normalization remains the next bounded deadline investigation; spec/profile
privacy scans and hard CPU/RSS preemption remain outside this correction.
No new source authority, receipt, activation, registration, resource ceiling,
version, release or dataset authorization follows from these local checks.
