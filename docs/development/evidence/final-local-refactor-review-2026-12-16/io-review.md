# Independent final IO and architecture review

No actionable findings in the assigned IO extraction/runtime/architecture scope.

Reviewed candidate branch `codex/final-accumulated-review-20261216` against base
`31ed9b3595c7da1f8255b05acfc225af82bbdc38`. The root agent performed the task's
one authoritative remote fetch. This reviewer did not fetch, change candidate
or Git files, commit or push. All new execution output is beneath the local proof directory
`/private/tmp/apa-final-io-review-20261216`. Proof-only logs and scripts named
below remain there and are not shipped with this portable report. Fixtures and generated rows were fictional/synthetic; no database,
source dataset or external provider was used.

## Scope and evidence

Read both entire coordinator/helper pairs, both entire new test modules and the
entire architecture test; compared their complete delta to HEAD, with governing
AGENTS, generation guide, accepted boundary/determinism/publication/resource
ADRs and changed ownership/OpenSpec contracts. `io-reviewed-files.json` records
complete bytes, SHA-256 and baseline hashes and distinguishes full runtime/test
review, changed contract review and context.

Verified: original admission/check order and explicit findings callback sites;
numeric-only cache/key/identity/TTL/nonoverwrite branches; same old-module
worker entry and same-function alias; isolated sample copy, finite child/session,
stdin/environment, timeout/kill/reap and temporary lifetime; extrapolation
arithmetic; parent-first relational/original independent order and unchanged
seed/batch stream; original invocation budget; cumulative per-batch numeric
statistics/work/memory/output bytes/progress/relationship evidence; live JSON
cap/limited-writer/budget hooks; batch iterator and format lifetime; coordinator
ownership of metadata/manifest/report, identity-bound publication/rollback,
post-commit completed callbacks and failure cleanup. New owners have no reverse
coordinator/transport dependency. Public imports and contracts remain frozen.

Fresh independent focused gate:

```
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider \
  --basetemp=/private/tmp/apa-final-io-review-20261216/pytest \
  tests/test_scalable_writer.py tests/test_capacity_calibration.py \
  tests/test_application_architecture.py tests/test_scalable_publication.py \
  tests/test_scalable_relational.py tests/test_dataset_capacity.py \
  tests/test_contract_fixtures.py -q
```

192 passed, 1 skipped in 47.87s (`focused-tests.txt`). The skip is the
Linux-specific spawn/RSS accounting case on this macOS host. Real spawned
workers, process cleanup and real calibration entry points were exercised by
applicable existing/focused tests. No prior review verdict was used as evidence.
The already completed full suite was not repeated by this scoped reviewer.

`differential.py` independently loads the HEAD IO modules and compares them to
the final candidate using current common generation/validation dependencies.
28 differential cases passed (`differential.txt`, `differential-results.json`):

- 24 scalable cases cover CSV, JSON and Parquet; independent and relational
  graphs; success and batch/prepublication/completed-notification faults.
  Complete bundle artifact bytes, public result, error type/text and callback
  traces match under controlled clock and resident-memory observations. No
  artifact exclusions were needed.
- Four capacity cases cover logical/PostgreSQL models and independent/relational
  sample policy. Fresh/cache result models and complete cache bytes match under
  controlled numeric child measurements and clocks. AST comparison separately
  proves the moved worker body is identical, and the moved calibration opt-in
  body is identical after renaming its explicit findings callback.

`git diff --check` passes for the modified tracked IO/architecture/ownership
files in scope. This review found no necessary runtime, test or contract fix.

## Limits

Controlled equivalence does not establish real-time or RSS numerical identity,
performance/capacity gains, hard preemption, crash durability or cross-platform
resource accounting. It proves extraction parity against HEAD with the common
candidate validation implementation; the separate validation-policy delta is
owned by another final reviewer. Review of documentary evidence records and
inventory portability is owned by the root/documentation review. No dataset
approval, public transformation activation, release approval or remote CI result
is provided.
