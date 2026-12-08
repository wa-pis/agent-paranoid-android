# Generate With Multiple Processes

The unreleased checkout provides an explicit Python API for process-based
generation and an opt-in streaming CSV bundle export. Use a reviewed
`DatasetSpec` and an explicit seed. Ordinary generation keeps the legacy seed
stream unless an eligible streaming export is explicitly requested.

## Return Rows From Python

Save this as an importable Python script and run it from a regular terminal:

```python
from pathlib import Path

from test_data_agent.adapters.parallel_generation import (
    ParallelGenerationPolicy,
    generate_dataset_parallel,
)
from test_data_agent.core.limits import GenerationBudget
from test_data_agent.io.readers import load_dataset_spec


def main() -> None:
    spec = load_dataset_spec(Path("dataset_spec.yaml"))
    rows = generate_dataset_parallel(
        spec,
        seed=42,
        policy=ParallelGenerationPolicy(
            workers=4,
            max_rows=750_000,
            max_cells=18_750_000,
        ),
        budget=GenerationBudget(max_seconds=600),
    )
    print({entity: len(values) for entity, values in rows.items()})


if __name__ == "__main__":
    main()
```

The policy permits those bounds; it does not change the row counts in the
specification. `max_rows` is per entity and `max_cells` covers every entity
combined. With no explicit `max_rows`, the configured generation row cap applies
(100,000 by default). The default cell cap is 10,000,000, workers default to one
and cannot exceed four. The existing generation time budget applies unless a
`GenerationBudget` is supplied. This API does not change database/profiling caps.

## Export Large CSV Bundles

Use `--stream-csv` when a reviewed specification contains one independent,
valid-mode entity without relationships, constraints or separate business rules:

```bash
test-data-agent generate dataset_spec.yaml --stream-csv --workers 4 \
  --count 750000 --seed 42 --format csv --output generated-large
```

This is an execution option in the base package. It needs neither an extra
installation nor PyArrow or DuckDB: CSV batches use Python's CSV writer
directly. The earlier Arrow/DuckDB comparison remains a separate benchmark.
The opt-in CLI policy permits at most 1,000,000 rows and 25,000,000 cells, with
four workers by default. `--workers` accepts one through four and requires
`--stream-csv`; the count comes from the specification or `--count`.
The flag selects CSV if `--format` is omitted; an explicit non-CSV format is
rejected, even when the saved specification defaults to another format.
Existing generation time and output byte budgets still apply: their defaults
are 300 seconds and 512 MiB for the entire artifact bundle. These settings do
not raise database or profiling budgets.

The equivalent Python export takes an explicit typed policy and requires CSV
as the effective output format:

```python
from pathlib import Path

from test_data_agent import generate_dataset_bundle
from test_data_agent.adapters.parallel_generation import ParallelGenerationPolicy
from test_data_agent.core.settings import OutputFormat
from test_data_agent.io.readers import load_dataset_spec


def main() -> None:
    result = generate_dataset_bundle(
        load_dataset_spec(Path("dataset_spec.yaml")),
        output_folder=Path("generated-large"),
        output_format=OutputFormat.CSV,
        seed=42,
        count=750_000,
        streaming=ParallelGenerationPolicy(
            workers=4, max_rows=750_000, max_cells=18_750_000,
        ),
    )
    print(result.row_counts)


if __name__ == "__main__":
    main()
```

The exporter validates each tile before writing and checks primary-key
uniqueness and final row counts across tiles. It stages CSV, specification,
validation report and manifest under the existing atomic bundle transaction;
failed validation, cancellation or a byte/time limit prevents partial bundle
publication. CSV quoting, CRLF, scalar formatting and spreadsheet-formula
neutralization are preserved. Global key sets still grow with row count;
streaming payloads does not provide constant memory or a hard RSS cap.

Specifications with relationships, constraints, multiple entities, non-valid
mode or a business-rule applier use the existing complete-dataset path and its
usual row cap. Streaming-specific bounds do not authorize a larger fallback
run. The source-profile route rejects `--stream-csv`; file-derived,
review/approval and MCP workflows retain their current checks and routing.

Eligible exports use `tiled-v1`; the manifest's existing
`reproducibility.generator_algorithm_version` records that engine. Reusing the
same specification, seed, dependency versions and engine preserves CSV bytes
across worker counts. These bytes can differ from the legacy generator under the
same seed. A fallback keeps the legacy engine and records its existing version.

## Seeded Results

The engine is `tiled-v1`. Its fixed logical tiles contain up to 4,096 rows and
have separate RNG and Faker streams derived from the engine version, seed,
entity name and tile index. Tile width is part of the engine version, not a
user batch-size setting. Absolute row indices preserve identifier ranges and
declared identifier pools.

For the same specification, seed and dependency versions, worker counts one,
two and four produce the same ordered rows. Results differ from the ordinary
legacy generator under the same seed. Keep the engine version with any results
you retain; switching engines is a change to seeded generation semantics.

Each worker count uses a process pool, including one worker. A coordinator and
the platform's multiprocessing helper processes are additional processes. The
row-returning API's coordinator collects tiles in order, then applies the existing global
relationship/constraint solver and mandatory privacy/schema validation. Separate
business-rule files and semantic-provider callbacks are not accepted by this API.

## Memory And Failure Behavior

At most one tile per worker is in flight. The returned dictionary still contains
the entire dataset, so memory grows with generated rows and global validation
state. Row/cell/time bounds do not provide a hard RSS limit or constant-memory
generation. Choose workers using measurements from the same workload.
The [parallel benchmark evidence](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/dataset-scale-estimation-performance/parallel-generation-evidence.md)
records repeated worker-count comparisons and their limits.
On the recorded 750k x 25 fixture, four workers took a median 47.7 seconds versus
72.3 seconds with one, with observed peak RSS around 1.9 GiB for both. These
measurements cover generation, mandatory checks and CSV work, not CLI bundle
publication; choose using your own workload and available memory.

The coordinator attempts to stop and join workers after completion, errors,
cancellation or a deadline. Worker failures cross the boundary as value-free errors. This
API creates no data files or scratch datasets and publishes no partial bundle.
SIGTERM, SIGKILL, repeated interrupts and OS cleanup failures cannot promise
graceful cleanup.

The row-returning Python path above is separate from CLI/MCP planning, approval receipts,
bundle manifests and atomic export. Those workflows do not silently select it.
It has no source-row input and does not add the folder workflow's source-row
overlap checks. Retain the existing reviewed file workflow when those checks or
publication artifacts are required.

See the [performance proposal](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/dataset-scale-estimation-performance/proposal.md)
for the remaining forecast, general streaming export and workflow integration scope.

## Streaming Backend Experiment

The separate benchmark compares Python/Arrow against the same producer with
DuckDB staging and global uniqueness checks. It uses four workers, 4,096-row
tiles, the fictional 25-field fixture and seed 42; it preserves mandatory checks
and verifies exact CSV hashes against this full-dataset API. It rejects global
rules and relationships and does not change the API above or CLI/MCP routing.

From a checkout with the `profiling` extra installed:

```bash
python scripts/benchmark_streaming_generation.py \
  --output openspec/changes/dataset-scale-estimation-performance/streaming-generation-results.json
```

The default is three repetitions of both backends at 100,000 and 750,000 rows.
The RSS monitor needs permission to read numeric `ps` process statistics. Only
measurements and digests are retained; synthetic CSV and DuckDB spill files
are created under a private temporary directory and removed after each run.
See the [streaming comparison](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/dataset-scale-estimation-performance/streaming-generation-evidence.md)
for measured stages, peak process-tree RSS and limitations. Python key tracking
still grows with row count; the DuckDB 128 MiB buffer setting is not an RSS cap.
