# Independent local review: capacity calibration extraction

Recorded 2026-12-16 (Europe/Samara). No runtime/test finding remains. This record
covers the local uncommitted `codex/extract-capacity-calibration` candidate at
`31ed9b3595c7da1f8255b05acfc225af82bbdc38`, compared with the preserved
`codex/extract-scalable-entity-writer` checkout at the same HEAD plus its exact
59-path candidate. Root resolved/fetched default `origin/main` once this task;
this reviewer did not fetch again. File hashes describe local bytes, not a
future commit, remote CI, merge, release or dataset authorization.

This reviewer authored no candidate code, tests, documentation or Git state.
Only bounded fictional proof scripts/results and this review were written in
`/private/tmp/apa-capacity-calibration-independent-20261216`. No database,
provider, issuer, source rows, network posting, commit or push was used.

## Source and architecture review

Independent AST comparison proves `_budget_findings`, public function arguments
and return annotation, and the complete original safety/schema/forecast/initial
findings/opt-in prefix are exact. The entire moved calibration body is exact
after only replacing its two `_budget_findings` calls with the explicit typed
callback and adding a docstring. The 49-line `_calibrate` worker and old module
bootstrap are exact ASTs. The same worker function is re-exported, and the child
command remains `python -m test_data_agent.io.capacity`. The lower owner has no
reverse coordinator/CLI/MCP/agent import. Its legitimate workflow import remains
lazy and confined to synthetic child generation. Pure `generation.capacity`
is unchanged.

The public coordinator retains admitted inputs and original forecast identity;
`calibrate_capacity` receives the original typed spec/estimate, database,
sample rows, workspace/cache policy and findings callback. It owns calibration
admission, bounded cache reads, sample copy, isolated process lifetime,
extrapolation and optional cache write. Arithmetic, callback positions, error
text/order, finite settings and graph/independent cleanup remain unchanged.

Cache policy is preserved precisely: foreign headers and caught read/parse/
model/identity failures do not authorize a cache overwrite; recognized headers
with expiry or key misses retain the existing fresh-calibration/write path.
Only numbers and allowed stage names are reused. The one-hour nonnegative age
window, 128-KiB reader bound and full machine/dependency/spec/settings key remain
unchanged. No blanket nonoverwrite promise is invented for every expired or
invalid artifact. The sample policy caps time at 25 seconds only when an
execution policy is present; parent timeout remains bounded at 30 seconds or
the shorter request remainder. No allowance, source access or public activation
is added.

The public function becomes 141 -> 13 lines. The former 240-line module becomes
55 lines plus 214 calibration lines (269 combined, +29). This separates
ownership; it establishes no defect, net code shrink, speedup, expanded capacity
or hard CPU/RSS/durability guarantee. Accepted ADR-0005/0015/0027 are unchanged.

## Independent executable evidence

`run_version.py` executes 56 controlled cases independently against the exact
old and new checkouts. All public result fields, serialized cache records,
sample inputs, bounded subprocess command/options, output limit, deadline and
failure-protocol traces are exact. Cases cover all formats, legacy/scalable/
relational engines, worker counts, fresh and numeric-only cache hits, key/model/
identity/age/read-size failures and their distinct overwrite behavior, effective
legacy load counts, PostgreSQL forecasting, opt-in and sample/cell/workload
admission, missing dependencies and exit/timeout/cancellation/kill-race paths.
Clocks, environment/dependency-key inputs and numeric child measurements are
controlled test inputs. Interpreter/temp path identities are normalized after
asserting their correct current invocation values. No complete process
environment or rows are retained. Cleanup assertions in this controlled proof
verify protocol calls and actual temporary-directory removal, not real child
liveness or a new failure campaign.

`real_calibration.py` separately executes nine real public calibrations per
checkout: CSV/JSON/Parquet times legacy/scalable/relational, using actual two
workers for scalable and relational engines. All nine pairs match static public
results and actual generated-file byte measurements; original callers are
unchanged and workspaces empty afterward. The only excluded measurement fields
are `calibration_seconds`, `duration_seconds`, `duration_stages_seconds` and
`calibration.seconds`. These are successful integration runs, not a new real
failure/liveness or performance campaign. Controlled results compare these
measurement fields exactly. No uncontrolled duration or whole-artifact identity
is claimed. Existing real subprocess/timeout/all-format/relational tests also
remain unchanged and pass.

After the runtime/test freeze, this reviewer independently ran:

```text
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider \
  tests/test_capacity_calibration.py tests/test_dataset_capacity.py \
  tests/test_scalable_relational.py tests/test_application_architecture.py \
  tests/test_contract_fixtures.py tests/test_activation_patches.py
154 passed, 1 skipped in 23.18s

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m ruff check --no-cache \
  src/test_data_agent/io/capacity.py src/test_data_agent/io/capacity_calibration.py \
  tests/test_capacity_calibration.py tests/test_application_architecture.py
All checks passed!
```

The skip is the existing platform-specific capacity case. Separate source-bound
test-author records show sixteen public characterization cases passing before
runtime changes (3.99 seconds), with the original coordinator hash unchanged
and the new module absent. Those exact baseline tests remain a prefix of the
final file. Two direct-helper/alias cases and architecture enforcement complete
the final author pair: 75 passed, Ruff passed. This is preservation evidence,
not a red-test/defect claim. The five-file root runtime/test/allowlist freeze
matches the independently reviewed bytes.

## Inherited integrity and bookkeeping

A separate read-only auditor compared all 1,641 tracked and current untracked
paths. All 59 original source paths/states/bytes remain intact. In this candidate
53 inherited paths outside six declared shared files are unchanged. The entire
200-file previous active-change set, six schema archive originals, seven privacy,
seven normalization and seven writer records, 27 canonical baselines, 33 ADR
paths, 25 public fixtures and dependencies/version retain their bytes. The old
eight inventory rows and historical debt-ledger prefix are exact. Ownership docs
contain insertions only. Earlier source-bound reviews remain historical and do
not certify this extraction.

All fourteen retained activation/test patch files are byte-exact. The current
13-patch compose/reverse/recompose chain independently passed across 20 targets;
the retained alternative `activation-registration.patch` is not executed by
that chain. No patch rewrite or new overlay occurred. The new OpenSpec has one
requirement and six scenarios, preserving existing baseline policy.

The successful root complete gate was read through `Release checks passed`:
6,731 passed, 25 skipped, 92.52% coverage. Lint, mypy on 180 source files,
compilation, licenses/dependency policy, 28 direct privacy/SQL tests, operational
budgets, both schema-freshness checks and synthetic quickstart all pass. These
root results were inspected, not independently rerun as another complete gate.

Final sequential reread confirms the local verification, eight local completed
tasks and one open delivery task, exact nine-change inventory with three new
evidence files and old eight rows unchanged, and the appended debt-ledger
record. Strict documentation/inventory tests pass 66, MkDocs succeeds, all 37
OpenSpec entries pass (27 baselines and ten change entries including template),
and whitespace checking passes. The completed logs are immutable. Final carry
audit covers all 69 candidate paths: 14 complete reviewed files, 53 unchanged
inherited paths and these two self-excluded review outputs. No finding remains.
The manifest binds final full file bytes and completed proof/read-evidence logs.

The active change retains delivery/archival as pending. No commit, push, remote
CI or reviewed merged delivery is certified here. The report and manifest
exclude their own hashes to avoid a cycle. Root copies them verbatim, performs
post-copy checks into separate logs and produces the final complete-candidate
hash result; that later root file is not part of a circular dependency or an
independently executed second full gate.

## Proof locations

The proof directory contains controlled/real old-new scripts, results and
comparison summaries, static AST checks, focused pytest/Ruff logs and the
inherited `carry-audit` records. `reviewed-files.json` binds those proof files
and separately read source-bound author/root evidence. These temporary paths
describe local evidence; the portable report/manifest belong to the active
change. They approve no future commit, public artifact or dataset.
