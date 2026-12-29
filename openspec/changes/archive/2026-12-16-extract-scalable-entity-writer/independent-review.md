# Independent local review: scalable entity writer extraction

Recorded 2026-12-16 (Europe/Samara). No remaining correctness, safety or
compatibility finding was found. R1 is resolved, and the final local
verification, task list, debt ledger, inventory and completed gate records
have been reread sequentially against the frozen runtime/tests.

## Scope and identity

The candidate is `codex/extract-scalable-entity-writer` at
`31ed9b3595c7da1f8255b05acfc225af82bbdc38` plus uncommitted changes. The root
agent fetched and remotely resolved default `origin/main` once for this task;
this reviewer did not fetch again. The exact comparison source is the preserved
`codex/bound-normalization-deadlines` checkout at the same HEAD plus its
46-path local candidate. `reviewed-files.json` binds full reviewed file bytes
and separately lists unchanged inherited paths. It is local file-hash evidence,
not an exact future commit or remote-CI approval.

This reviewer did not author candidate code, tests, documentation or Git state.
Only independent proof scripts, results and this report were written under
`/private/tmp/apa-scalable-writer-independent-20261216`. All test inputs were
fictional and output directories were bounded temporary locations. No database,
provider, issuer, live data, network posting, commit, push or release was used.
This is technical agent review, not human acceptance or release approval.

## Source and architecture review

The lower `io.scalable_writer` owns one entity file, its limited writer and
CSV/JSON/Parquet wrappers, batch consumption/checks, cross-entity state updates
and generating progress. Typed invocation-local state preserves individual
per-batch additions, completed-row cadence, worker-memory high-water, output
bytes and relationship metrics. The coordinator explicitly passes the admitted
policy, original invocation budget, current batch factory, JSON row cap and
resident-memory reader. No captured dependency defaults or reverse imports were
introduced. Parquet imports remain lazy.

Independent AST comparison confirms `_batches`, `scalable_validation_report`,
the `_LimitedWriter` class and public entry arguments are exact. After the
declared state/input substitutions, removal of the helper's final return and
normalization of the explicit current-iterator guard, the moved entity body is
exact. The metadata/report/manifest, before-publication callback, identity-bound
publication, rollback, exception cleanup, completed notification and public
result tail are exact after state-field substitution. The active iterator is
created after header/format admission and closes before format/file resources.
The coordinator retains the same `_LimitedWriter` class object, live override
hooks, process scheduling and budget creation.

The 166-line coordinator function becomes 78 lines. The former 279-line module
becomes 175 lines plus the new 156-line writer (331 combined, an increase of 52).
This is an ownership extraction, with no demonstrated defect, net code shrink,
performance gain, new API or capacity guarantee. ADR-0003/0005/0014/0015 remain
accepted and unchanged; no source access, activation, policy ceiling, dependency
or version change is included.

## Independent executable evidence

`run_version.py` was executed separately against the exact preserved source and
candidate, followed by `compare_results.py`. `static_review.py` independently
checked the AST and call/import ownership. All completed successfully.

- Six controlled old/new pairs cover CSV, JSON and Parquet for independent and
  relational engines. Real generation is retained while monotonic time,
  resident-memory readings and returned batch timing/memory observations are
  controlled. Every artifact byte, statistics file, manifest, public result,
  original-budget accounting and callback sequence/time matches exactly.
- Twelve real-clock pairs cover all three formats, both engines and one/two
  workers. Three further edge-mode pairs cover all formats. Dataset/report/spec
  artifacts, public results, static statistics and original-budget work match.
  The manifest matches after removing only the statistics artifact's digest.
- Nine failure pairs start real two-worker spawn processing before disk failure,
  batch-check failure or `KeyboardInterrupt`, across all three formats. Two
  additional pairs exercise the coordinator JSON-row cap and memory override.
  Exception type/text and observed work match; previous output remains intact,
  owned staging is absent and children are reaped. Workers are witnessed alive
  before the injected failures. Existing publication/overwrite/post-commit
  tests additionally remain unchanged and pass.

For uncontrolled runs the only excluded statistics fields are
`generation_and_validation_seconds`, `writing_seconds`,
`task_generation_seconds`, `task_validation_seconds`, `elapsed_seconds` and
`process_tree_peak_upper_bound_bytes`. The only manifest exclusion is
`reproducibility.output_sha256["generation_statistics.json"]`; that original
digest is first checked against the actual statistics file. Real progress
timing/frequency is observational and excluded from exact comparison; controlled
pairs prove exact callback cadence. No uncontrolled whole-artifact identity or
new hard CPU/RSS/durability guarantee is claimed.

After the final runtime/test freeze, this reviewer independently ran:

```text
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider \
  tests/test_scalable_writer.py tests/test_dataset_capacity.py \
  tests/test_scalable_relational.py tests/test_scalable_publication.py \
  tests/test_application_architecture.py tests/test_contract_fixtures.py
168 passed, 1 skipped in 21.02s

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m ruff check --no-cache \
  src/test_data_agent/io/scalable.py src/test_data_agent/io/scalable_writer.py \
  tests/test_scalable_writer.py tests/test_application_architecture.py
All checks passed!
```

The skip is the existing platform-specific capacity case. The separate test
author's source-bound record shows eight public preservation cases passing
before extraction, with the original coordinator hash unchanged after the run.
This is preservation characterization, not red-test/defect evidence. The final
75-test author pair and five-file gate freeze have been read; their frozen
runtime/test hashes agree with this review.

## Inherited integrity and bookkeeping

A separate read-only inherited-candidate auditor compared all 1,641 tracked
paths and current untracked paths. All 46 original paths/states/hashes remain
unchanged in the preserved source checkout. In the new candidate, 43 inherited
paths are byte-identical; only the declared shared debt ledger, inventory and
documentation allowlist receive additive scope updates. All six archived schema
originals, fourteen complete activation/test patches, seven privacy records,
seven normalization records and 193 prior active-change files retain their
bytes. All 27 canonical baselines, 33 ADR paths and 25 public fixtures remain
unchanged. The prior seven inventory rows and historical debt-ledger prefix
remain intact. Earlier source-bound reviews are retained as history and do not
certify this extraction.

The new proposal/design/delta specification matches the implementation and
preserves one requirement/five scenarios. The first root full gate completed
with 2 failures, 6,705 passes, 25 skips and 92.49% coverage. Both activation
composition tests fail because the ownership-document replacement prevents
reversing the historical capacity overlay; an earlier registration patch then
cannot unwind. R1 requires preserving the original target block and locating
the new explanation outside historical hunks, with all fourteen patch files
unchanged. The root restored both ownership documents, then added the writer
explanation outside historical patch hunks. This reviewer read the corrected
additions and independently reran `tests/test_activation_patches.py`: 2 passed
in 2.73 seconds. Runtime/test hashes remain unchanged. `finding-R1.json`,
`first-full-gate-failed.log` and `corrected-activation-pytest.log` retain the
actual observation and correction. The root's repeated complete gate was read
through `Release checks passed`: 6,707 tests passed, 25 skipped and 92.49%
coverage. It also passed repository lint, mypy on 179 source files, compilation,
licenses/dependency policy, 28 direct API privacy/SQL tests, operational resource
checks, both schema-freshness checks and synthetic quickstart smoke. These root
results were inspected, not independently rerun as another complete gate.
The inherited auditor additionally executed the current 13-patch composition
through compose/reverse/recompose across 20 targets. The full retained byte set
contains 14 files: historical alternative `activation-registration.patch` stays
byte-identical and is not part of that current 13-patch chain.

The final sequential reread confirms the corrected ownership additions,
`local-verification.md`, actual gate counts and limitations, eight completed
local tasks and one open delivery task. The inventory exactly matches its
generator: eight active changes, three evidence files for this extraction and
the prior seven rows unchanged. The debt ledger's historical prefix remains
exact and its new section records R1, the actual successful results and the
52-line aggregate increase without a shrink/performance claim. No source-bound
historical record was rewritten to certify this extraction.

Completed immutable root records were read directly: final documentation/
inventory tests passed 66 cases; strict MkDocs built successfully; strict
OpenSpec reports all 36 valid (27 baselines and nine change entries including
the template), with no failures and empty stderr. The existing informational
template/long-requirement notes are not failed checks. Independent whitespace
checking passed. The final carry refresh covers all 59 candidate paths: 14
reviewed complete files, 43 unchanged inherited paths and the two separately
excluded review outputs. Its ownership guard confirms every old line is
retained and only insertions were made in both ownership documents.

The manifest binds those 14 final complete files and the 43 inherited paths,
plus the completed local proof logs. The report/manifest exclude their own
hashes to avoid a cycle. The root will copy these two outputs verbatim, run
post-copy checks into separate logs and produce its final full-candidate
hash verification; that later root file is not claimed as an independently
executed complete gate or included in a circular hash dependency here.

The change stays active. Commit, push, remote CI, independent review of any
future commit and reviewed merged delivery remain pending; archival is not
authorized by this local record. Baseline/fixtures and retained activation
patches are not modified by the mechanical extraction.

## Local proof locations

The local proof directory contains `run_version.py`, base/candidate result
JSON/logs, `compare_results.py`, `comparison-results.json`, `static_review.py`,
`static-review-results.json`, focused pytest/Ruff logs and the `carry-audit`
proof/results. Their full SHA-256 values are in `reviewed-files.json`. These
temporary paths describe local evidence; the source-bound portable report and
manifest are the records intended for the active change.
