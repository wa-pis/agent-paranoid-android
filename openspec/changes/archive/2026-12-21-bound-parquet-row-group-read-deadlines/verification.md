# Baseline verification

Pinned `0cacc7dab9df3ae8301fb9d55f041523bdf3beee` (merged #780) with PyArrow
26.0.1. The adapter, CLI and registered MCP handler used fictional local
Parquet and an injected clock. These results describe the existing code.

- A 257-row, two-group fixture read the next one-row batch after the clock
  expired at the end of the first batch. No cells from the late batch
  were inspected.
- Three one-row groups arrived as one Arrow batch. Expiry before the
  first advance still let that batch decode.
- Expiry inside the first group of the footer size or null-statistics walk
  allowed visits to two later groups. In the footer case the adapter also
  started a decode before rejecting.
- Calls that expired during the adapter returned their existing deadline
  failure and did not publish an artifact. Timely controls passed; all
  input bytes were preserved. Expiry after the adapter returned stopped
  publication in MCP, while CLI could publish a complete profile. That
  separate CLI finalization behavior stays out of this change.

All 17 baseline probes and 55 existing focused tests passed as observations;
the probes assert the current gap, not the proposed behavior. Implementation
regressions should check operation order and the absence of a subsequent iterator
request, advance, or metadata access at an expired checkpoint. Exercise
exhaustion and invalid/missing null-stat fallback, and expire the captured
MCP deadline while the local deadline is still live. Include a group
larger than 256 rows, several tiny groups, groups that fit individually but together exceed a cumulative limit, a valid
zero-row Parquet file, and a source-free evidence comparison with the pinned
baseline. No real input or external service is needed.

## Local implementation verification

The branch was fast-forwarded to `68d6915366dc8187237312c8b67325f1da90ae3d`
(merged #782). Its CI, Security, Documentation, Containers and OpenSSF
Scorecard workflows succeeded: 51 checks passed and four were skipped.

### Deadline regressions

`tests/test_parquet_row_group_deadlines.py` runs real Arrow against fictional
fixtures and injects a clock at a specific operation. It verifies there is
no subsequent operation after expiry at group selection, batch advance,
end of group, an early or final footer chunk, or a late null-statistics
result. Missing or invalid statistics cannot turn a timeout into unknown
evidence. The CLI leaves new output absent and preserves previous output
when asked to overwrite. The registered MCP handler stops when only the
captured request deadline has expired, without exposing values or paths
or writing a profile. Zero-row and cumulative nested-cell, decoded-byte,
and dictionary-expansion controls exercise timely behavior. The 19
deadline cases fail on unmodified #782; the four controls pass there
and all 23 pass with the implementation.

### Compatibility and measured cost

Separate processes compared the pinned #782 tree with this implementation
using PyArrow 26.0.1. Eight fixtures cover mixed known and unknown evidence
(507 rows over groups of 300, 204, 1, and 2 rows), empty files with zero or
one encoded group, a capped distinctness lower bound, nested cells,
dictionary expansion, tiny groups, and nullable buffer rounding. All 16
Python and MCP profile JSON pairs matched byte for byte, and all eight MCP
summaries matched. The mixed fixture's serialized profile SHA-256 was
`b93879d8c50b2ca0d285fbb932b5580621b2f4e00f097b69cc1d8bd462ba61dd`.
All 13 input files were unchanged and no fictional value markers were
disclosed.

Each nested and dictionary group passed alone but the combined files
exceeded their respective allowances (five cells and 43,008 decoded bytes)
on both versions; MCP left no artifact. A nullable 210-row fixture consumed
98,067 decoded bytes on #782 and 98,070 when charged per group. Only #782
admitted it at 98,068 bytes; both admitted it at 98,070 bytes. This is
validity bitmap rounding, under the same per-batch accounting rule.

Seven warmed adapter runs on the same 4,096 fictional rows had a median
of 26.52 ms before and 27.12 ms after when written as one group. For
4,096 one-row groups, the medians were 42.47 ms and 155.34 ms. This
one-column stress case measures the extra cost of per-group reads,
rather than predicting timings for other datasets. Arrow's default
decode threading is retained.

### Independent review

The independent reviewer checked the adapter and the shared footer helper
against the OpenSpec boundaries, including budget propagation and the
validation reader. All 219 focused tests passed. The reviewer reran the
compatibility comparison and found the same 16 equal profiles, eight equal
summaries, unchanged inputs and expected budget decisions. No actionable
findings remained. The review covered these SHA-256 digests:

- Adapter: `b180bdd54a2a592fd2e159baf3c8ccf676b18c88e32ec658664bdcf5b7989667`
- Footer helper file: `59a03502034e8d4d7070aed5cf688d242c018947ba94c209dbd6200d7c985cf5`
- Deadline tests: `28b117abdeb71e7b71d83a17e900d082c853b5c2b3cdd55252150678e253980f`

The 29 combined adapter and MCP finalization deadline cases passed on
MCP 1.28.1; the main local test environment used MCP 2.2.0.

### Repository checks

`scripts/check_release.sh` passed on Python 3.13.14: 6,924 tests passed,
25 were skipped, and coverage was 92.68% (85% required). Lint, type checks,
dependency checks, operational budgets, schema freshness, and the synthetic
quickstart also passed. Strict MkDocs and all 34 strict OpenSpec validations
passed. These local checks preceded publication of the implementation.
Reviewed delivery and confirmation on the merged revision remain open.
