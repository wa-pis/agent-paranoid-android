# ETL Rehearsal Follow-up Validation

Local verification on 2026-12-08:

- Live examples and documentation: **54 passed** in 7.15 seconds.
- The relational regression imports all three generated tables into an in-memory
  SQLite target; four invalid target mutations are rejected.
- The same regression corrupts each corresponding CSV input and verifies fixed,
  value-free CLI failures with no driver traceback; original CSVs are restored.
- Ruff on the new rehearsal and touched live-example regression: passed.
- Mypy on the rehearsal with the project configuration: passed.
- Strict MkDocs and `project-evidence-and-onboarding` OpenSpec checks: passed.
- A separate end-to-end CLI rehearsal passed with 12 rows per entity, four
  rejected mutations, seed 24680, unchanged generated CSVs and removed temp output.
  Its metadata-only result is in `etl-rehearsal-results.json`.

The initial manual launcher used a noncanonical temporary-directory alias and
exited with code 2; rerunning with the canonical temporary path succeeded. The
published rehearsal commands use checkout-relative output paths. No filesystem
policy was relaxed, and this trial was not used as a performance measurement.

The native Standard security scan did not start: the tool refused reuse of a
target whose checkout no longer matches recorded scan history. No scan ID,
findings, security coverage or external-audit completion is claimed. No recorded
history or target guard was altered. Independent review and an actual participant
pilot remain open tasks; the ETL rehearsal does not substitute for either.
