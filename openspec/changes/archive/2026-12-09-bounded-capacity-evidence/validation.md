# Validation

Final local verification on 2026-12-08, synthetic fixtures only:

- Full pytest with `--cov=test_data_agent --cov-fail-under=85`:
  **3034 passed, 10 skipped**, 73.94 seconds, **92.03% coverage**.
- Focused harness/documentation regressions before the 10M experiment:
  **99 passed**; final budget-forwarding tests **7 passed**.
- Ruff on all three benchmark drivers and touched regression files: passed.
- Mypy on the three drivers with `--explicit-package-bases --implicit-reexport`:
  passed. The project configuration otherwise applies; this invocation permits
  the existing instrumentation helpers' re-exported imports.
- `mkdocs build --strict`: passed.
- Strict OpenSpec validation of `project-evidence-and-onboarding` and
  `bounded-capacity-evidence`: passed.
- `git diff --check`: passed.

The first full run found a documentation-gate failure: new changes declared
`skip_specs` but the repository requires a spec delta for each active change.
Documentation requirements were added; the gate was retained. The final full
run above includes that correction and the final experimental row-budget option.

## Measurement Acceptance

- Default-budget flat schedule: 16 valid measurements, eight expected 10M
  pre-worker budget rejections; completed true and measured sources unchanged.
- Explicit 10M/four-worker follow-up: two valid measurements, identical complete
  CSV hashes, completed true and sources unchanged.
- Serial relational schedule: four valid measurements, repeated per-table CSV
  hashes, independently validated saved rows and broken-formula rejection.
- Every accepted measured bundle passed privacy/schema/report and applicable
  global checks, artifact fingerprints, private modes and temporary cleanup.
- No production defaults, source access, privacy policy or public runtime
  contracts were modified. No database or external AI service was needed.

This verifies a dirty development checkout by recorded source fingerprints;
it does not certify remote main, a published release, statistical anonymity,
an independent security audit or customer adoption. External review and a
participant pilot remain open in the parent change's tasks.
