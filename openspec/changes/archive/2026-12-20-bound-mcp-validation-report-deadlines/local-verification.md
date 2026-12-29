# Local verification

The fixture was a valid two-row fictional generated bundle. The strict MCP SDK
handler used a controlled one-second invocation. On
`73c6a7b189322cae7c5a74330139b7ac840d2ac3`, expiry during response
preparation, report JSON serialization (ordinary or scalable validation), or
directory sync after report installation incorrectly returned success.
The baseline failed all seven refusal or race checks and passed both timely
controls.

The candidate passed all nine cases on MCP 1.28.1 and 2.2.0. They cover
both output modes, ordinary and scalable validation, expiry after installation,
and two distinct destination changes. Report bytes match the existing CLI
serializer. The generated inputs stay unchanged, and refusal responses omit
workspace paths and generated values.

Independent local review compared six files from timely ordinary and scalable
validation against the base: the responses with and without a requested report,
and the two report files. Each matched byte for byte. A separate fake-clock
probe did not impose the default 300-second limit on a 600-second request.
Both historical activation patch composition checks passed. The review narrowed
the documentation to the rollback writer's existing identity check; it left no
open findings.

The full local release gate passed 6,892 tests (25 skips, 92.65% coverage),
including lint, types, dependencies, operational budgets, schema freshness and
the seeded quickstart. Strict MkDocs and all 35 OpenSpec entries passed on this
branch. Remote delivery and merged CI remain open.
