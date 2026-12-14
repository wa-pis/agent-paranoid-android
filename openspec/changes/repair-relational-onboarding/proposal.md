# Change: Repair relational onboarding and example reconciliation

## Why

The published repeat-validation example collides with the generation report.
The Russian guide describes two tables while using a three-table fixture.
The e-commerce rehearsal checks foreign keys and row formulas but does not
require order totals to equal their saved items, and its repeat validation
omits the external business rules.

## What Changes

- Use a distinct repeat-validation report and executable EN/RU instructions.
- Review the fictional example metadata with existing exact DECIMAL and native
  per-order aggregate constraints; reuse its rules during repeat validation.
- Independently reconcile saved line and order totals, including empty orders,
  before a bounded in-memory SQLite load using integer cents.
- Retain all four target refusal controls and value-free result summaries.
- Keep the historical relational benchmark on its original separate five-rule
  fixture; preserve its source hashes and no-grouped-total limitation.
- Keep housekeeping synchronous in the documentation builder's disposable Git
  repositories so their lifecycle ends before temporary cleanup.
- Check the generated OpenSpec inventory snapshot in the existing Docs CI job.
- Update the bilingual roadmap toward first-run usefulness, external pilots and
  a bounded PostgreSQL DDL proposal; keep proposed features separate from shipped.

## Safety And Compatibility

No generation engine, DatasetSpec schema, source access, public command
registration, transformation activation, dependency or runtime budget changes.
Only fictional local fixtures and bounded temporary outputs are used. Existing
CLI options are unchanged; help uses a fresh report filename. Example money
columns become reviewed fixed-scale DECIMAL, so its outputs must be regenerated.
No external pilot, human audit, release or proposed importer is claimed.
