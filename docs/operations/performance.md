# Performance Evidence

Performance depends on the specification, enabled checks, serializer, engine,
dependencies and host. These are local experiments, not capacity guarantees or
independent competitive benchmarks. All workloads use fictional specifications;
no database, source rows or external AI service is needed.

The historical measurements below were collected on the 1.5.0-based development
checkout preserved at `fcd2790b`. They are not measurements of stable 1.8.1 or
the new main-based review branch. Ported drivers have fresh correctness checks;
new performance claims require new measurements. See the
[review handoff](../development/project-feedback-review.md).

## Evidence Register

| Experiment | Workload | What it establishes |
| --- | --- | --- |
| [Bounded capacity and workers](https://github.com/wa-pis/agent-paranoid-android/blob/fcd2790b7b78cb9e79df33d5a4fc5de3ee7f3ed4/openspec/changes/bounded-capacity-evidence/benchmark.md) | 100k/1M rows × 25 fields; serial and 1/2/4-worker streaming | Sixteen valid attempts, within-engine hashes, sampled RSS; 10M requests rejected by the experiment budget |
| [Explicit 10M streaming](https://github.com/wa-pis/agent-paranoid-android/blob/fcd2790b7b78cb9e79df33d5a4fc5de3ee7f3ed4/openspec/changes/bounded-capacity-evidence/ten-million-benchmark.md) | 10M rows × 25 fields; four-worker streaming | Two valid repeats, identical CSV hashes, explicit opt-in row budget; runtime defaults unchanged |
| [Relational workflow](https://github.com/wa-pis/agent-paranoid-android/blob/fcd2790b7b78cb9e79df33d5a4fc5de3ee7f3ed4/openspec/changes/bounded-capacity-evidence/relational-benchmark.md) | 1k/10k rows per entity; three related entities | Four valid attempts with independent saved-row rule and FK checks |
| [Public CSV baseline](https://github.com/wa-pis/agent-paranoid-android/blob/fcd2790b7b78cb9e79df33d5a4fc5de3ee7f3ed4/openspec/changes/public-streaming-csv/public-csv-benchmark.md) | 100k and 750k rows × 25 fields; serial and four-worker streaming | Full bundle latency, validation stages, CSV bytes, process-tree RSS and artifact audits |
| [Generation dispatch](https://github.com/wa-pis/agent-paranoid-android/blob/fcd2790b7b78cb9e79df33d5a4fc5de3ee7f3ed4/openspec/changes/generation-dispatch-performance/benchmark.md) | Same sizes; 16 before/after pairs | Paired optimization evidence, exact within-engine bytes and memory tradeoffs |
| [Streaming backend experiment](https://github.com/wa-pis/agent-paranoid-android/blob/fcd2790b7b78cb9e79df33d5a4fc5de3ee7f3ed4/openspec/changes/dataset-scale-estimation-performance/streaming-generation-evidence.md) | Same sizes; Python/Arrow versus DuckDB | Benchmark-only sink comparison; not public CLI performance |

Each report links raw JSON with environment, source hashes and measurements.
Historical measurements describe their recorded source snapshots, including
uncommitted code. They do not automatically describe the latest release or tree.
Do not combine speedups from different experiments into one product claim.

The initial public CSV baseline recorded median API times of 18.909 / 11.141 s
at 100k and 140.921 / 80.160 s at 750k (serial / streaming). At 100k streaming
used more total sampled RSS: 569.5 versus 301.9 MiB. At 750k it used less:
764.4 versus 1,939.3 MiB. These historical figures include validation passes
subsequently optimized; use the linked paired reports for later changes.

## Reproduce On Your Checkout

Use the installed development environment. First run a bounded smoke experiment
with a new report path, then the documented measurement sizes:

```bash
.venv/bin/python scripts/benchmark_public_csv.py \
  --rows 1000 --repeats 2 --output /tmp/apa-csv-smoke.json

.venv/bin/python scripts/benchmark_public_csv.py \
  --rows 100000 750000 --repeats 3 --output /tmp/apa-csv-measurement.json
```

The harness requires assertions enabled and numeric `ps` process statistics.
It records all attempts, source hashes, dependencies, seed 42, validation
coverage, CSV sizes/hashes and stage times. Only accept `completed: true`.
Historical reference hashes, when available for a size, are checked too;
a changed algorithm may require a separately reviewed reference update.
Never overwrite historical evidence to make a new run pass.

Both modes use one 25-field valid-mode entity without relationships or business
rules. Engines have different seeded streams: require byte identity within an
engine, not across engines. Three repetitions run in fresh subprocesses with
alternating path order. Keep other heavy workloads idle during measurement.

The original public CSV harness caps each case at 750,000 rows, 4 GiB output and 600 seconds,
with an outer 660-second deadline. Temporary generated bundles are audited and
removed. Process-tree RSS is sampled concurrently; it may count shared pages
more than once or miss brief peaks, and is not a hard memory cap. Streaming
primary-key tracking still grows with row count.

## Latest Bounded Measurements

The 2026-12-08 local experiments recorded these median API times (two repeats per measured case):

| Rows | Legacy serial | Streaming, 1 worker | Streaming, 2 workers | Streaming, 4 workers |
| ---: | ---: | ---: | ---: | ---: |
| 100,000 | 5.827 s | 6.396 s | 3.487 s | 2.751 s |
| 1,000,000 | 57.968 s | 61.626 s | 31.698 s | 22.956 s |
| 10,000,000 | Unmeasured | Unmeasured | Unmeasured | 225.162 s |

At 1M, legacy/4-worker streaming sampled process-tree peaks were 2547.3/764.0
MiB; at 100k they were 267.6/547.8 MiB. More workers trade memory for speed,
and one-worker streaming is slower than legacy in this fixture. These are
explicit local experiment budgets, not raised runtime defaults. Source hashes,
ranges, output sizes and interpretation are in the linked raw evidence.

The separate relational experiment generated 1k/10k rows in each of customers,
orders and order_items; all repeats passed saved-row rules and foreign keys.
Its serial high-water RSS includes independent audit and is not directly
comparable to sampled process-tree peaks.

The separate 10M experiment explicitly permits 10M rows and 250M cells with the
same 4 GiB output/RSS-monitor and 600-second generation bounds. Both attempts
passed and CSV hashes match. API times were 224.400–225.925 s; maximum sampled
tree RSS was 1600.7 MiB and CSV size 2,817,651,145 bytes. These measurements do
not raise the default row ceiling or opt source-profile/approval/MCP routes in.

## Unmeasured Capacity

Ten-million-row legacy, one/two-worker streaming and large relational workloads
remain unmeasured. The earlier default-budget experiment rejected 10M under
its 1M ceiling; those rejections are retained separately from the later opt-in
10M/four-worker successes. Independent competitor comparisons and customer
adoption remain unestablished. Do not extrapolate linearly. Further experiments
must review row/cell/output/time budgets, key-tracking memory and disk capacity,
then retain failed or budget-rejected attempts as evidence.

For a relational correctness demonstration use [Related Tables](../getting-started/related-tables.md).
For task-level usefulness use the [pilot scorecard](../getting-started/product-validation-pilot.md#pilot-scorecard).

## Current Harness Smoke

On 2026-12-08, four fresh-process runs at 1,000 rows (two per engine) completed
with artifact audits, cleanup and identical within-engine CSV hashes. The
[raw smoke report](https://github.com/wa-pis/agent-paranoid-android/blob/fcd2790b7b78cb9e79df33d5a4fc5de3ee7f3ed4/openspec/changes/project-evidence-and-onboarding/smoke-results.json)
records environment and source fingerprints. This verifies the harness on the
local development tree; its small workload is not a throughput or scale claim.


## 2027 Roadmap: Current-Source Smoke

On 2026-12-09, clean development commit
`bac0a60644785540a1e1e8a154ebe7be2366dd4e` passed six bounded smoke runs:

| Workload | Repeats | API time range | Verification |
| --- | ---: | --- | --- |
| 1,000 rows × 25 fields, legacy CSV | 2 | 0.07599–0.07603 s | Full artifact audit, identical repeated CSV bytes, scratch removed |
| 1,000 rows × 25 fields, four-worker tiled CSV | 2 | 0.31144–0.31215 s | Full artifact audit, identical repeated CSV bytes, scratch removed |
| 1,000 rows per entity, customers/orders/order_items | 2 | 0.49771–0.50225 s | Saved-row rules/FKs, broken-formula rejection, hashes, permissions and cleanup |

Raw reports: [CSV](../development/evidence/2027-smoke-csv.json) and
[relational](../development/evidence/2027-smoke-relational.json). They retain
source fingerprints, dependencies, budgets and outcomes. Only machine-specific
interpreter and temporary-root locations are replaced with placeholders. Python
3.13.14 and 14 logical CPUs were reported on macOS ARM64; 43 GiB free disk was
observed before measurement. Installed package metadata is 1.8.2rc1; these runs
measure the recorded development sources, not a new release artifact.

The first CSV invocation could not start because the execution sandbox denied
`ps`, before a report or workload was created. It is an environment-admission
failure, not a generator failure. The successful invocation allowed the existing
process-statistics collector without changing the harness or runtime budgets.

CSV sampled process-tree peaks were at most 74,792,960 / 387,481,600 bytes for
legacy / tiled CSV. Relational RSS uses serial process high-water measurement
including preparation/audit and is not directly comparable. Sampled RSS is not
a hard memory cap; brief peaks may be missed and shared pages counted repeatedly.
At this small size worker startup dominates; these times are not capacity,
speedup, regression or external-pilot evidence. No 100k/1M/10M rerun is claimed.
The historical reports above remain unchanged.

```sh
python scripts/benchmark_public_csv.py --rows 1000 --repeats 2 --output /tmp/apa-current-csv.json
python scripts/benchmark_relational_csv.py --rows 1000 --repeats 2 --output /tmp/apa-current-relational.json
```

Use new report paths, enabled assertions and system process statistics. Preserve
failed or budget-rejected attempts; review available disk/RSS before larger runs.
