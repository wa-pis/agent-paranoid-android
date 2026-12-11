# Relational CSV Evidence

Measured on 2026-12-08 using the bundled fictional customer/order/order-item
fixture, seed 24680, two fresh-process serial repetitions per size.

| Rows per entity (three entities) | Median API seconds (range) | Median preparation seconds | Median independent audit seconds | Peak process RSS, MiB |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 0.207 (0.206–0.208) | 0.004 | 0.068 | 67.6 |
| 10,000 | 1.767 (1.759–1.776) | 0.004 | 0.663 | 102.9 |

All four attempts passed: exact per-entity row counts, both foreign keys,
schema/constraint/privacy validation, five business rules independently checked
after decoding saved CSVs, broken line-total rejection, manifest hashes, private
permissions and temporary-output cleanup. Each table's CSV hash repeats at
each size. Source hashes were unchanged during the run.

## Reproduce

```bash
.venv/bin/python scripts/benchmark_relational_csv.py \
  --rows 1000 10000 --repeats 2 --output /tmp/apa-relational-results.json
```

Choose a new report path. [Raw results](relational-results.json) retain every
attempt, source/fixture hashes, versions and timing/memory metadata. Only the
bundled fictional inputs are used. No database or AI provider is involved.

Preparation includes profiling and spec inference; API time includes generation,
business-rule application, mandatory/report validation and bundle publication.
Independent audit is outside API time and includes saved-row schema/relationship/
business checks, corrupted-formula rejection and artifact/permission checks.

Budgets: 10k rows per entity, 128 MiB output, 60-second generation and 90-second
outer timeout. Runtime defaults remain unchanged. Single-process high-water RSS
includes imports, preparation and independent audit (which holds extra decoded
copies). There are no child generation workers. It is not a generation-only
memory measurement, not a hard RSS cap and not directly comparable to sampled
process-tree peaks from the flat streaming experiment.

The two formulas calculate order amount and item line_total independently; order
totals are not reconciled against grouped item sums. This small, local fixture
does not establish large relational capacity, inferred business truth, independent
audit, production readiness or real customer adoption.

Environment:

```json
{
  "python": "3.11.2 (v3.11.2:878ead1ac1, Feb  7 2023, 10:02:41) [Clang 13.0.0 (clang-1300.0.29.30)]",
  "platform": "macOS-27.2.1-arm64-arm-64bit",
  "dependencies": {
    "agent-paranoid-android": "1.5.0",
    "Faker": "40.35.0",
    "pydantic": "2.13.4",
    "PyYAML": "6.0.3"
  }
}
```
