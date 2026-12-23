## Why

Ordinary dataset validation creates a local input budget, but the JSON
branch stops checking it after inventory. On merged #793, the CLI can
publish a report after late text reading, JSON parsing, or row
inspection. MCP ultimately rejects an expired request but may still do
the remaining JSON work.

## What Changes

- Check the existing input deadline around bounded text reads and
  decoding, during the JSON depth scan, and after native parsing.
- Check during nested row inspection and before handing rows to the
  validator. Preserve the captured MCP request deadline.
- Preserve on-time JSON decoding, handling of non-array artifacts, error
  order, and existing limits on files, rows and scalar cells.

## Impact

- Affected spec: `artifact-contract`.
- Affected code: ordinary JSON admission in `io/readers.py` and optional
  deadline checks in bounded JSON helpers.
- Other formats, scalable validation, manifest preflight and report
  publication keep their own contracts.
