# Change: Measure bounded public CSV capacity and worker scaling

## Why

Existing public-path measurements end at 750k rows with four streaming workers.
The external feedback calls for scale and CPU evidence. A bounded experiment
can measure 1M without changing runtime defaults and explicitly reject 10M.

## What Changes

Add a benchmark-only driver using the existing instrumented public bundle call,
artifact audit and concurrent process-tree RSS monitor. Let the existing worker
accept explicit keyword-only worker/row bounds while preserving its defaults.
Keep legacy serial distinct from tiled-v1 streaming; compare byte hashes across
all streaming worker counts and repetitions at each size.

## Protocol And Budgets

- One fictional entity, 25 fields, seed 42, all checks enabled.
- 100k and 1M rows, serial legacy and streaming at 1/2/4 workers, two repeats.
- Fresh subprocesses; rotate path order between repeats; no concurrent heavy work.
- 1M maximum rows, 25M cells, 4 GiB output, 600-second generation budget,
  660-second outer deadline, sampled 4 GiB process-tree RSS stop threshold.
- A 10M request is recorded as budget_rejected before spawning a worker. It is
  never counted as a successful measurement or evidence of 10M support.
- Existing preflight, actual-byte, free-space and mandatory checks remain active.
- Retain failed attempts, metadata, source hashes and summaries; remove generated
  temporary bundles and keep value-free errors. Refuse existing report paths.

Sampled RSS is not a hard OS cap and may miss brief peaks/count shared pages.
Primary-key tracking remains O(rows); legacy materializes row payloads. Stage
wall times are coordinator observations, not pure worker CPU. This is not a
relational benchmark or an independent performance audit. No production API,
policy, defaults, manifest schema or safety guarantees change.

## Separate Relational Protocol

After the flat experiment, use the bundled fictional customers/orders/order_items
fixture at 1k and 10k rows per entity with seed 24680 and two fresh-process repeats.
Measure preparation and the public generation call separately from the independent
saved-CSV schema, foreign-key and business-rule audit. Verify that a broken line
total is rejected and all CSV hashes repeat. Record single-process high-water RSS
including audit; it is not comparable to sampled process-tree RSS as an exact peak.
Keep 10k rows/entity, 128 MiB output, 60-second generation and 90-second outer
budgets. The serial worker has no subprocesses; timeout cleanup owns it. This
small experiment has no hard RSS cap and does not measure large relational scale.

## Follow-up 10M Streaming Protocol

After the fixed 100k/1M schedule passed, an explicit `--row-budget 10000000`
permits a separate streaming-only 4-worker experiment at 10M rows, two repeats.
The default experiment budget remains 1M; production defaults remain unchanged.
Use 250M cells with the same 4 GiB output, sampled 4 GiB RSS stop, 600-second
generation and 660-second outer deadline. The 1M streaming observed peaks
(764 MiB at four workers) and 23-second API time justify a bounded attempt, not
a capacity claim. CSV output is expected around 2.7 GiB; global key storage is
still O(rows). Check free disk before starting. Keep every failure/timeout and
never raise these time/RSS/output limits to make it pass.

Preserve the first measured driver as `measured-benchmark-capacity.py`; its hash
matches the original report. The later opt-in row-budget extension is a distinct
source snapshot and receives its own report, tests and fingerprints.
