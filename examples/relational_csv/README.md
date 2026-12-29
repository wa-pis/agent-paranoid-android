# Runnable Relational CSV Example

This fictional customer/order/order-item dataset demonstrates a reviewable multi-table
workflow with inferred relationships and deterministic business rules.

```bash
examples/relational_csv/run.sh out/relational-example
```

The launcher profiles the input folder, writes `inferred_dataset_spec.yaml`
using the independently authored synthetic money bounds in `decimal-fields.yaml`,
and applies the fixed example review in `configure_spec.py` to produce
`dataset_spec.yaml`. It generates three tables with seed `24680`, applies
`rules.yaml`, and independently validates the generated bundle with the same
external rules. For a new domain, stop after `infer-spec`, review every
relationship, field and rule, then run the remaining commands manually.

The CI regression verifies that generated order foreign keys reference only
generated customers, formula and temporal rules pass, and no source rows are
reported as copied.

The two relationships are `customers.customer_id → orders.customer_id` and
`orders.order_id → order_items.order_id`. The reviewed native aggregate mapping
sets each `orders.amount` to the sum of its `order_items.line_total` values;
an order without items has amount zero. The existing customer aggregate also
sets `customers.orders_amount_total` from its orders. Item totals are
`quantity * unit_price`, and order dates remain ordered. Monetary fields use
exact `DECIMAL(8,2)` metadata, not binary floating point. Parent order quantity
and unit price are separate synthetic attributes and do not determine amount.
The review retains the inferred parent amount formula and reverse
`order_items → orders` relationship as rejected candidates for inspection.

Inspect `generated/business_validation_report.json` for rule failures and
`revalidation_report.json` for schema/relationship/constraint/privacy and
business-rule checks. Both generation and revalidation explicitly receive
`--business-rules "$ROOT/rules.yaml"`; the report records the same rule digest.
The regression independently reloads saved CSVs and that file, checks all
rules, and proves that broken totals fail validation.

Run the executable regression from the development environment:

```bash
.venv/bin/python -m pytest tests/test_live_examples.py \
  tests/test_relational_etl_reconciliation.py -k relational -q
```

Only this bundled fictional input runs all stages automatically. For a new
source, review the specification before the generation command.

The performance driver `scripts/benchmark_relational_csv.py` separately retains
the historical inferred numeric workload with [five benchmark rules](benchmark-rules.yaml),
copied unchanged from commit `0c7e63ac`; its reports do not measure Decimal money
or order/item financial reconciliation.

## Try A Target ETL Load

After the launcher completes, run from the installed development environment:

```bash
.venv/bin/python examples/relational_csv/check_etl.py \
  out/relational-example/generated
```

The rehearsal loads only the fictional example's generated CSVs into a fresh
in-memory SQLite database. It projects the required fields into three explicit
target tables with primary keys, foreign keys, formula, status and date checks.
Before loading, independent bounded `Decimal` arithmetic verifies each saved
item formula and each order's grouped item sum. SQLite stores money as integer
cents and repeats the grouped-sum check after import, including orders without
items. No tolerance or float-to-decimal recovery is used.
It checks imported row counts and deliberately attempts four invalid updates;
both foreign keys, the item formula and temporal ordering must reject them.
Each invalid update is rolled back. The target database is closed and discarded.
Only row counts, a reconciliation flag and the number of rejected cases are printed; no row values or
SQL/driver diagnostics are returned on failure.

Expected summary for the launcher default:

```json
{"financial_totals_reconciled": true, "rejected_invalid_mutations": 4, "row_counts": {"customers": 12, "order_items": 12, "orders": 12}, "target": "sqlite_memory"}
```

The target is specific to this fictional schema and accepts at most 10,000 rows
per entity after the existing bounded bundle reader. It is an executable ETL
rehearsal, not a generic database adapter, an external database connection,
a participant pilot or a production-readiness claim. The regression corrupts
the four input CSV cases and a parent total, verifies value-free CLI failures,
and demonstrates rejection of a fractional order/item mismatch even when
ordinary schema and foreign-key validation passes without an aggregate rule.
