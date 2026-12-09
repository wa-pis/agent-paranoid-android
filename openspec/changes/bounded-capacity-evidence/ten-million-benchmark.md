# Explicit 10M Streaming Evidence

Two fresh-process runs on 2026-12-08 generated the complete fictional 10M-row,
25-field CSV bundle through the public exporter with four streaming workers,
seed 42 and all mandatory/report checks. Runtime defaults were unchanged.

| Measure | Result |
| --- | ---: |
| Median API seconds | 225.162 |
| API seconds range | 224.400–225.925 |
| Maximum sampled concurrent tree RSS, MiB | 1600.7 |
| CSV bytes | 2,817,651,145 |
| Valid attempts | 2/2 |

Both CSV hashes match:
`5571ec3d624de7e1a98261ccc33b53ed906365e1485e45e8ab857b968246d90b`.

Each run passed exact header/row-count/ordered-unique-key checks, mandatory and
all four report-section coverage checks, manifest/output hashes, private file
and folder modes, no partial staging and temporary-output removal. Source hashes
were unchanged during measurement. Only metadata and digests are retained.

## Reproduce

```bash
.venv/bin/python scripts/benchmark_capacity.py \
  --rows 10000000 --row-budget 10000000 --workers 4 --repeats 2 \
  --output /tmp/apa-ten-million-results.json
```

Choose a new report path. [Raw results](ten-million-results.json) retain both
attempts, stage timing, validator calls/row coverage, policies, environment and
source fingerprints. The experiment is distinct from the earlier default-budget
schedule, which rejected 10M before generation. Those earlier rejections remain
valid records under that schedule's explicit 1M ceiling.

## Budgets And Limits

The opt-in experiment permits 10M rows and 250M cells. Output remains capped at
4 GiB, generation at 600 seconds and the subprocess at 660 seconds. The monitor
stops at a sampled 4 GiB process-tree RSS; it is not an OS-enforced memory cap.
About 53 GiB free disk was observed before starting. Actual bytes, free-space,
schema, privacy, validation and global-key checks stayed enabled.

API time excludes process startup and the independent post-generation artifact
audit. RSS samples cover process lifetime, may double-count shared pages and
may miss brief peaks. Worker compute overlaps coordinator validation; stage
times do not sum worker CPU. Streaming key tracking is still O(rows).

This is a local flat valid-mode fixture without relationships or business-rule
callbacks. No 10M legacy, one/two-worker or relational run is established here.
Two repeats do not establish an SLA, automatic crossover, independent audit,
privacy certification or arbitrary-domain capacity. Production defaults and
approval/MCP integration were not expanded.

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
