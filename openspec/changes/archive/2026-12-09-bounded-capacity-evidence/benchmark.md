# Bounded Public CSV Capacity and Worker Evidence

Measured on 2026-12-08 on the recorded local development tree, with all
mandatory and report checks enabled. These are local results with two repeats,
not independent benchmarks, release acceptance or general capacity guarantees.

## Results

| Rows | Path | Median API seconds (range) | Peak sampled tree RSS, MiB | CSV MiB |
| ---: | --- | ---: | ---: | ---: |
| 100,000 | Legacy serial | 5.827 (5.805–5.849) | 267.6 | 26.9 |
| 100,000 | Streaming, 1 worker | 6.396 (6.384–6.407) | 265.4 | 26.9 |
| 100,000 | Streaming, 2 workers | 3.487 (3.426–3.548) | 355.3 | 26.9 |
| 100,000 | Streaming, 4 workers | 2.751 (2.712–2.789) | 547.8 | 26.9 |
| 1,000,000 | Legacy serial | 57.968 (57.626–58.310) | 2547.3 | 268.7 |
| 1,000,000 | Streaming, 1 worker | 61.626 (61.543–61.708) | 382.3 | 268.7 |
| 1,000,000 | Streaming, 2 workers | 31.698 (31.598–31.799) | 509.9 | 268.7 |
| 1,000,000 | Streaming, 4 workers | 22.956 (22.868–23.044) | 764.0 | 268.7 |

The 10M requests are recorded as `budget_rejected` before worker creation:
no 10M rows were generated or timed. `completed: true` means the fixed schedule
finished with valid measurements and expected rejections; it does not mean all
requested sizes were supported. All successful attempts passed artifact audits,
private permissions, staging cleanup and exact within-engine CSV hash checks.
Streaming hashes also agree across 1/2/4 workers at each measured size.

## Reproduce

```bash
.venv/bin/python scripts/benchmark_capacity.py \
  --rows 100000 1000000 10000000 --workers 0 1 2 4 --repeats 2 \
  --output /tmp/apa-capacity-results.json
```

Choose a new report path. [Raw results](results.json) retain every attempt,
phase times, validator invocation counts/row coverage, output sizes/hashes,
environment and source fingerprints. The source fingerprint check passed at
completion. Repeating the run on different source/dependency snapshots is a
new experiment; do not overwrite this evidence.

## Protocol And Interpretation

One fictional valid-mode entity, 25 fields, seed 42, without relationships or
business rules. Legacy uses its serial engine; streaming uses `tiled-v1`.
Cross-engine bytes differ intentionally. Each attempt starts in a fresh process;
path order rotates between repeats. No tests or other heavy verification were
intentionally run during the measurements.

Generation has 600 seconds and the subprocess has 660 seconds. Explicit local
experiment bounds are 1M rows, 25M cells, 4 GiB output and a sampled 4 GiB RSS
stop threshold. Runtime defaults remain unchanged; preflight, actual-byte,
free-space, privacy, schema and applicable global checks remain enabled. The
original public benchmark retains its 750k default ceiling.

API wall time excludes interpreter startup, specification preparation and the
independent post-generation artifact audit. Streaming generation/IPC phases
are coordinator observations while worker computation overlaps validation.
RSS is the maximum sampled concurrent process-tree sum during subprocess
lifetime, including startup; it may count shared pages multiple times and miss
brief peaks. The stop threshold is not an OS-enforced cap. Streaming global
primary-key tracking still grows with row count.

Two repeats give only limited evidence about noise. A single worker comparison
uses the same tiled engine; legacy/streaming comparisons also change engines
and validation organization. These results do not isolate multiprocessing as
a sole cause, establish a universal crossover, or prove relational scalability.

Environment:

```json
{
  "python": "3.11.2 (v3.11.2:878ead1ac1, Feb  7 2023, 10:02:41) [Clang 13.0.0 (clang-1300.0.29.30)]",
  "platform": "macOS-27.2.1-arm64-arm-64bit",
  "logical_cpus": 14,
  "dependencies": {
    "agent-paranoid-android": "1.5.0",
    "Faker": "40.35.0",
    "pydantic": "2.13.4",
    "PyYAML": "6.0.3"
  }
}
```

## Measured Driver Snapshot

The default-budget schedule above used the preserved
[measured driver](measured-benchmark-capacity.py), whose SHA-256 matches the
`source_sha256` entry in `results.json`. The working driver was subsequently
extended with an explicit row-budget option for a separately recorded 10M
streaming experiment. Its default remains 1M. Do not treat the later source
snapshot as the source originally measured here.
