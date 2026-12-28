# Related Tables

English · [Русский](../ru/getting-started/related-tables.md)

Use the bundled fictional e-commerce example to create `customers → orders →
order_items`. Run from a source checkout with the package installed in your
active Python environment. Choose a new output directory; no database, AI
provider or production data is needed.

## Profile And Infer

```bash
test-data-agent profile-example examples/relational_csv/input \
  --no-cache --output out/relational/profile.json

test-data-agent infer-spec out/relational/profile.json \
  --count 12 \
  --decimal-fields examples/relational_csv/decimal-fields.yaml \
  --output out/relational/inferred_dataset_spec.yaml
```

The profile contains metadata for three entities. The decimal declarations use
independently authored fictional bounds; they do not infer source money extrema.

## Review The Contract

```bash
python examples/relational_csv/configure_spec.py \
  out/relational/inferred_dataset_spec.yaml \
  out/relational/dataset_spec.yaml
```

This example-specific review rejects the inferred reverse `order_items → orders`
relationship and the old order row-total formula, retaining both as rejected
candidates. It confirms the existing native aggregate mapping: each
`orders.amount` is the sum of its `order_items.line_total` values, including zero
for an order without items. The customer aggregate sums that customer's orders.
Money uses exact `DECIMAL(8,2)`; order quantity and unit price remain independent
synthetic attributes.

Inspect `dataset_spec.yaml`: row counts, primary keys, sensitivity, distributions,
date ranges, relationships and constraints. The two active links must be
`orders.customer_id → customers.customer_id` and
`order_items.order_id → orders.order_id`. An inference confidence is not domain
approval. For a new domain, review the candidate yourself and define its actual
business rules before generation; this fixed review script is only for the
fictional example.

## Generate And Revalidate

```bash
test-data-agent generate out/relational/dataset_spec.yaml \
  --seed 24680 --format csv \
  --business-rules examples/relational_csv/rules.yaml \
  --output out/relational/generated

test-data-agent validate out/relational/dataset_spec.yaml out/relational/generated \
  --business-rules examples/relational_csv/rules.yaml \
  --output out/relational/revalidation_report.json
```

Expect 12 rows in each of `customers.csv`, `orders.csv` and `order_items.csv`.
The manifest must report `synthetic=true`, `source_rows_copied=false` and
`validation_valid=true`. Generated identifiers are new, and child keys reference
generated parents. Repeat validation uses the same specification and business
rules, preserving `generated/validation_report.json`. For another repeat, choose
a new report filename.

## Independently Check Saved Data And ETL

```bash
python examples/relational_csv/check_etl.py out/relational/generated
```

The checker reloads saved output, checks PK/FK, reconciles each item using exact
`quantity * unit_price` and every order against its item sum, then imports into
fresh in-memory SQLite tables storing money as integer cents. SQLite repeats the
grouped-sum check, including empty orders. It must reject four invalid mutations:
two foreign keys, an item formula and reversed dates. Expect
`financial_totals_reconciled=true`, `rejected_invalid_mutations=4` and 12 rows per
table. The checker returns counts only and closes the temporary database.
This automated rehearsal is not an external participant pilot or proof that an
inferred contract correctly describes a new business.

## Complete Example And Recovery

```bash
bash examples/relational_csv/run.sh out/relational-example
python examples/relational_csv/check_etl.py out/relational-example/generated
```

The launcher repeats all stages for this fictional fixture with seed `24680`.
Use a new output directory; do not overwrite existing evidence. If validation
fails, inspect the saved report and contract locally. When input changes, use
`--no-cache`; the metadata cache fingerprints files and permissions but is not
cryptographic proof of unchanged input. Rule inference uses at most the configured
`--rule-sample-rows` (default 50,000).

For an explicitly reviewed non-sensitive enum in a new staged workflow, add the
same field-scoped `--local-category orders.status` during profiling. Free-text
`orders.cancellation_reason` is not eligible. The exception does not copy source
rows or expose categories to external advisors or default MCP responses.
See [Profiles And Specs](../concepts/profiles-and-specs.md) and the
[pilot scorecard](product-validation-pilot.md#pilot-scorecard).
