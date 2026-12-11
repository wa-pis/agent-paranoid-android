# Fictional banking scenario

## Why

The 2027 roadmap requests one bounded banking example before expanding the
scenario catalog. A source-free spec can exercise existing exact-money formulas,
aggregate mappings and saved-row validation without changing generation policy.

## What changes

Add a four-account, 24-transaction DatasetSpec with seed 2027, exact DECIMAL
postings, account-level aggregate reconciliation and a runnable count-only
verification script. Document the single-currency, end-of-period scope.

## Safety and compatibility

Only independently authored fictional metadata is used. No source reads,
providers, external SQL, new public package API or transformation activation.
Existing output directories reject; invalid-case artifacts live only in temporary
test directories. No runtime, budget, schema or release version changes.
