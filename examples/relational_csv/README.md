# Runnable Relational CSV Example

This fictional customer/order/order-item dataset demonstrates a reviewable multi-table
workflow with inferred relationships and deterministic business rules.

```bash
examples/relational_csv/run.sh out/relational-example
```

The launcher profiles the input folder, writes a reviewable spec, generates
three tables with seed `24680`, applies `rules.yaml`, and independently validates
the generated bundle. For a real domain, stop after `infer-spec`, review every
relationship and rule, then run the remaining commands manually.

The CI regression verifies that generated order foreign keys reference only
generated customers, formula and temporal rules pass, and no source rows are
reported as copied.

The two relationships are `customers.customer_id → orders.customer_id` and
`orders.order_id → order_items.order_id`. The rules calculate `orders.amount`
and `order_items.line_total` as `quantity * unit_price`, and enforce order date
ordering. This example does not reconcile order totals to sums of item totals;
that would require a separately reviewed cross-table aggregate rule.

Inspect `generated/business_validation_report.json` for rule failures and
`revalidation_report.json` for schema/relationship/constraint/privacy checks.
The ordinary `validate` command does not reload the external business-rule file.
The regression test independently reloads saved CSVs and that file, checks all
rules, and proves that a deliberately broken line total fails validation.

Run the executable regression from the development environment:

```bash
.venv/bin/python -m pytest tests/test_live_examples.py -k relational -q
```

Only this bundled fictional input runs all stages automatically. For a new
source, review the specification before the generation command.

## Try A Target ETL Load

After the launcher completes, run from the installed development environment:

```bash
.venv/bin/python examples/relational_csv/check_etl.py \
  out/relational-example/generated
```

The rehearsal loads only the fictional example's generated CSVs into a fresh
in-memory SQLite database. It projects the required fields into three explicit
target tables with primary keys, foreign keys, formula, status and date checks.
It checks imported row counts and deliberately attempts four invalid updates;
both foreign keys, the item formula and temporal ordering must reject them.
Each invalid update is rolled back. The target database is closed and discarded.
Only row counts and the number of rejected cases are printed; no row values or
SQL/driver diagnostics are returned on failure.

Expected summary for the launcher default:

```json
{"rejected_invalid_mutations": 4, "row_counts": {"customers": 12, "order_items": 12, "orders": 12}, "target": "sqlite_memory"}
```

The target is specific to this fictional schema and accepts at most 10,000 rows
per entity after the existing bounded bundle reader. It is an executable ETL
rehearsal, not a generic database adapter, an external database connection,
a participant pilot or a production-readiness claim. Target totals are not
reconciled against grouped item sums. The regression also corrupts each of the
four input CSV cases and verifies value-free CLI failures.
