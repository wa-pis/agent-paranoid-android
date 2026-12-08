# Roadmap

This roadmap describes intended product direction, not committed dates. Work is
prioritized from observed user needs and confirmed defects.

## Now

- Consolidate [performance evidence](operations/performance.md), exercise the
  three-table fictional onboarding example, and collect a measured
  [pilot scorecard](getting-started/product-validation-pilot.md#pilot-scorecard).
  Bounded 100k/1M worker measurements and a separate 10M/four-worker streaming
  experiment now have reproducible local evidence; large relational capacity
  remains unmeasured. Prepare an independent review using the
  [bounded audit scope](operations/external-review.md).

- Keep existing random-string construction after the
  [paired string-generation experiment](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/string-generation-performance/benchmark.md):
  retain checks and seeded output; the small, inconsistent public benefit does
  not justify the candidate's compatibility code. Preserve stage/RSS evidence.
- Validate [generation dispatch performance](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/generation-dispatch-performance/proposal.md):
  avoid irrelevant per-field distribution checks while retaining exact seeded
  values and safety boundaries. Paired public CSV evidence records stage/RSS
  changes, including the 100k ordinary sampled-memory increase and the smaller
  streaming total-time gain.
- Validate [CSV encoding performance](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/csv-encoding-performance/proposal.md):
  remove measured encoding overhead, retain exact CSV bytes and formula
  protection, and compare both public paths with unchanged checks and atomic
  publication. A balanced paired comparison at 100k/750k retains the two-line
  guard; local encoding gains do not imply a general end-to-end speed guarantee.
- Validate [normalization preparation](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/value-normalization-performance/proposal.md):
  avoid redundant metadata work for already typed values, retain scalar checks,
  decoding and copy-on-write identities, and measure both public CSV paths
  against the latest schema-validation results.
- Validate [schema-check preparation](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/schema-validation-performance/proposal.md):
  prepare field/type and primary-key metadata once per call, retain exact schema
  decisions, diagnostics and all privacy boundaries, and measure both public CSV
  paths against the latest recorded results.
- Validate [source-independent profiling](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/source-independent-profiling/proposal.md):
  apply shared safety and available-evidence inference to every source, preserve
  SQL alias/expression sensitivity under policy `1.1`, keep Parquet metadata-only,
  and extend exact bounded distinct counting to every streamed CSV input route.
  Cache format 9 refreshes richer name-risk metadata; generation remains shared
  after specification inference, with existing streaming and approval opt-ins.
- Validate [privacy signal strength](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/privacy-signal-strength/proposal.md):
  require context for weak SSN, card and credential semantics, preserve
  conservative privacy protection, and measure semantic accuracy separately
  on a synthetic corpus with hard negatives. Apply the same policy to existing
  weighted aggregate profiles without new queries. The current cache format refreshes
  prior inference.
- Validate [whole-column CSV semantics](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/whole-column-semantics/proposal.md):
  combine full-column detector counts, structural types and tokenized name hints;
  keep semantic decisions independent of row order and rare-value privacy
  protection separate. The current cache format recomputes earlier metadata.
- Validate [numeric CSV phone inference](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/numeric-phone-inference/proposal.md):
  retain numeric field types without weak phone semantics, preserve sensitive
  content suppression and explicit phones, align single-file/folder checks and
  reprofile older caches under the current inference policy.
- Validate [privacy detector dispatch](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/privacy-detector-performance/proposal.md):
  omit assignment and email regex calls only when a required literal character
  is absent and preserve exact recognition across all consumers. Completed
  [public CSV evidence](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/privacy-detector-performance/benchmark.md)
  records 21.77–23.85% less privacy-check time with unchanged output hashes.
- Validate [privacy-check preparation](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/privacy-validation-performance/proposal.md):
  prepare field metadata once per call and skip redundant classification of
  actual non-string scalars, retain every string detector and privacy boundary,
  and record new public-API evidence against the shared-validation baseline.
- Validate [shared CSV generation checks](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/shared-generation-validation/proposal.md):
  remove repeated validation within valid-mode CSV bundles and streaming tiles,
  preserve reports and mutation boundaries, and measure fresh public-API runs
  without replacing historical benchmark evidence.
- Validate the initial [generation performance](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/dataset-scale-estimation-performance/proposal.md)
  improvements: run-local distribution preparation and opt-in Python process
  generation with worker-independent `tiled-v1` streams, plus a benchmark-only
  comparison of Python/Arrow and DuckDB streaming sinks.
- Validate [explicit streaming CSV export](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/public-streaming-csv/proposal.md)
  for independent valid-mode specifications: opt in through Python or
  `generate --stream-csv`, retain batch/global checks and atomic bundles, and
  keep relationships and business rules on the existing path. It adds no
  dependency. General streaming, forecasts, hard RSS bounds and CLI/MCP
  review/approval integration remain planned.
- Complete [CSV-folder distinct tracking](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/csv-folder-distinct-tracking/proposal.md):
  remove the separate 10,000-value ceiling while retaining input and work budgets.
- Validate [streaming DuckDB profiling](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/streaming-duckdb-profiling/proposal.md):
  keep small and low-cardinality profiles on sets, reduce growing distinct-state
  memory through keyed streaming counts, and verify complete-profile equality
  and private temporary-file cleanup before release-candidate acceptance.
- Complete [validation consistency hardening](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/validation-consistency-hardening/proposal.md):
  typed CSV round trips, exact integer checks and formula/aggregate dependency order.
- Monitor migration feedback for the generation-contract corrections released
  in stable `1.3.2`.
- Run product-validation pilots against real development and analytics tasks.
- Fix onboarding friction reported by external users.
- Address confirmed `1.3.x` defects and routine dependency maintenance.

## Next

- Simplify CSV and database workflows using pilot feedback.
- Publish runnable real-world examples and short case studies built from
  synthetic fixtures.
- Improve diagnostics and documentation where users repeatedly need help.

## Later

- Add integrations only after demonstrated demand.
- Consider optional reporting and validation adapters when concrete workflows
  justify them.
- Evolve public contracts through the documented compatibility and deprecation
  policy.

Completed implementation history belongs in the
[changelog](https://github.com/wa-pis/agent-paranoid-android/blob/main/CHANGELOG.md),
[release evidence](release-evidence.md), and the
[OpenSpec archive](openspec-archive.md).
