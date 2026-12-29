# Local verification: scalable Parquet validation read deadlines

Source: signed main `dc4be07bf2550afe1d7c6c775c6cea8792b213e6` (merged #787).
The scalable bundle validator creates its execution-policy budget before
admission. Its Parquet reader previously waited until a row reached the
validator to check the time spent opening, reading and converting a batch.

The local patch reuses the same budget across all entities and checks the
captured MCP request deadline first when present. Its cooperative checkpoints
guard file and schema admission, batch reads including exhaustion, and row
conversion. The validation and artifact contracts remain unchanged.

## Fictional fixtures and compatibility

- Fake clocks around real Arrow operations cover file open, Arrow import
  and open, schema admission, iterator construction, late batches,
  conversion and empty and nonempty exhaustion. A two-entity validation
  uses one execution-policy deadline.
- The CLI returns its existing limit error and leaves the report path alone
  on late reads. Strict SDK MCP validation stops at the captured one-second
  deadline before conversion, even with 60 seconds allowed by the execution
  policy. Failed responses expose no values or workspace paths.
- Compared with exact main, six on-time CLI cases produced byte-identical
  command output and report files. Parquet, CSV and JSON were each checked
  with two batch sizes, using two fictional entities per bundle. All input
  bundle bytes stayed unchanged. The on-time strict MCP response and written
  report also agree with the generated bundle's validation report.

## Local checks

- 224 focused tests passed, including 16 new cases and the existing scalable
  relational, writer, publication, local CLI, ordinary Parquet and MCP
  validation suites. Ruff and mypy passed.
- Independent review reported no findings and reran 42 tests. Reviewed
  SHA-256 prefixes: reader `61d74c4d493a`, tests `52e568a9b750`,
  design `5b35d43601fb`, and specification delta `ecd85bd7c751`.

Delivery and baseline reconciliation remain open.
