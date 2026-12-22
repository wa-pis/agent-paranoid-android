## Why

The ordinary dataset reader creates one local input budget, but its CSV
branch stops checking that deadline after inventory. On merged #791, the
standalone CLI can read past expiry and publish a validation report. An MCP
request eventually rejects, but only after reading more rows.

## What Changes

- Check the existing input budget during CSV admission, row reads and
  conversion, including a late end of file.
- Stop before returning a late dataset to the validator. When the input
  reader has an MCP request deadline, retain its existing precedence.
- Preserve on-time CSV parsing, scalar decoding, cumulative input limits and
  the existing output contract.

## Impact

- Affected spec: `artifact-contract`.
- Affected code: the ordinary CSV branch of `io/readers.py`.
- Streaming validation, JSON/Parquet readers, profiling, and report
  publication keep their own contracts.
