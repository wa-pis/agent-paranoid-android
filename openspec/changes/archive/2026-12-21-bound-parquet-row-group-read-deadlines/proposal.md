# Check the Parquet profiler deadline before reading more row groups

## Why

On `0cacc7dab`, the shared Parquet profiler checks its deadline after
`iter_batches` yields. It can start native decoding after expiry, including
the first batch or part of a later row group. Two metadata walks also continue
through row groups after expiry. PR #780 covers what happens in MCP after
the adapter returns.

## What changes

- Check the original local profiling deadline and any captured MCP request
  deadline before selecting each row group, before each native batch pull,
  and before using the result of that pull.
- Check the same deadlines during the profiler's footer size and per-field
  null-statistics walks. Fail with the existing deadline error and return no
  partial profile.
- Keep the 256-row batch cap, the cumulative cell and expanded-byte limits,
  source privacy, and metadata semantics. Compare profiles byte for byte
  for timely inputs admitted by both versions.

## Impact

The shared Python profiler, CLI `profile-parquet`, and generator MCP
`profile_parquet` benefit without new arguments or settings. The contract is
in `safe-csv-profiling`, which already owns bounded Parquet profile evidence.
The standalone validation reader and caller work after the adapter returns
are outside this change.
