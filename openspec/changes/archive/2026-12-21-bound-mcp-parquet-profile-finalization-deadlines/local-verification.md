# Local verification

The strict SDK fixture uses a real fictional Parquet file and a controlled
one-second request. On `2e6b067b1f4134335f393e9f1d70b99f088f74d5`, expiry at
adapter return, schema-name classification, completed-profile safety,
summary preparation or JSON serialization still started another operation.
The existing code eventually refused, left no profile and retained the source
file. Five phase assertions failed on that base; its timely control passed.

The candidate passed all six checks on MCP 1.28.1 and 2.2.0. It stops before
the next operation, reports the existing sanitized deadline and leaves the
workspace unchanged. The timely control checks unchanged profile bytes and the
metadata-only response. Related MCP, Parquet, documentation, OpenSpec inventory
and activation checks passed 212 tests with one skip.

Independent review compared timely response and artifact bytes with the base
on both MCP major versions and found them identical. It verified that the
existing local deadline also stops finalization, that sensitive-name refusal
remains sanitized and that the writer preserves a competing destination
detected before publication or at rollback. Real stdio and both historical
patch composition checks passed. The review found no open issues.

The full local release gate passed 6,899 tests (25 skips, 92.66% coverage),
including lint, types, dependencies, operational budgets, schema freshness
and the seeded quickstart. Strict MkDocs and all 35 strict OpenSpec entries
passed on this branch. Remote delivery and merged CI remain open.
