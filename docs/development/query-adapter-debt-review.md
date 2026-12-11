# Query adapter acquisition: bounded debt review and corrective fix

Snapshot: 2026-12-11 (Europe/Samara), fetched main
`3b33a4a00fd5890a43dc534168f059e874c1ef9a`. The source branch was clean and
synchronized before investigation. This examines PostgreSQL/Trino query-source
profiling acquisition and existing parity evidence; it is not a whole-adapter
audit or proof that every source path is equivalent.

## Existing policy ownership

| Area | Shared owner or necessary adapter difference |
| --- | --- |
| SQL and physical-column authorization | `sql_query_source.py`: bounded local query inspection, AST subset, explicit wildcard expansion, alias/sensitivity/category/temporal guards |
| Profile normalization | `sql_query_profiling.py`: no-row schema checks, row-count/summary/category validation, aggregate batching and profile metadata |
| PostgreSQL acquisition | One bounded read-only session, filtered column metadata and optional wildcard discovery into a frozen explicit config; Boolean nullability |
| Trino acquisition | Table metadata then allowlisted selector filtering; YES/NO nullability and driver-description conversion; request budget across per-statement work |

The shared policy already has clear owners. Similar orchestration names do not
justify combining these different session and metadata-acquisition mechanisms.
No broad acquisition abstraction is proposed. Query profiles intentionally use
no-row schema inspection and aggregate evidence; missing content evidence remains
unknown. No additional row read, SQL shape or resource allowance follows from
this comparison.

## Confirmed exception-context defect

The PostgreSQL adapter converted unexpected acquisition errors with a fixed
`SqlQueryProfileError` raised inside its handler. `from None` kept displayed
chaining suppressed and the public message clean, but the direct Python error
still retained `PostgresQueryError` and the original driver object through
`__context__`. A fictional real-client/driver-shaped reproduction confirmed the
chain without a live database. The corresponding Trino adapter already raises
its fixed generic error outside the handler and retains no such context.

The correction moves only that generic PostgreSQL raise outside its handler.
The public type/message, recognized policy/profile-error propagation, session
cleanup, query policy and budgets are unchanged. It removes the retained chain
at the query-adapter boundary; it does not claim every lower-level client error
is detached when called in isolation, or that driver content was previously
shown in CLI/MCP output.

Three acquisition regressions failed before the fix and passed afterward:
connect, first metadata execute and first metadata fetch. They use actual client
code and fictional driver objects, assert both cause and context are absent,
check fixed output/traceback and verify acquired resources close. Two additional
checks preserve known policy/profile exception identity.

## Evidence and scope

Two separate read-only agents independently confirmed the same retention chain
and advised the small boundary correction. One compared the source-specific
acquisition/normalization owners; the other ran 510 existing query/client/privacy,
category, batching and budget checks on the baseline. Many shared cases
parameterize both adapters, including source-label privacy, unknown semantics
and temporal sensitivity. This is bounded evidence rather than a clone audit.

Initial corrected focused checks: **351 passed** across adapter/source/profiler,
temporal, authentication, actual clients, privacy provenance and Trino budgets.
Ruff and mypy passed. The matching active change
`detach-postgres-query-failures` and SQL-query baseline record the same detached
backend-failure contract. Final full-suite and independent exact-source review
belong to the implementation PR. No live source, real approval, provider,
dependency upgrade, version, release or new registration was exercised.

Archival PR #747 was developed separately and merged as
`bcdafacf47f0047363889b9623c24db0e1e55e9f`. That main was then merged into this
fix before final integration checks. Its moved files and inventory update remain
independent of this runtime correction. Other metadata-wiring coverage and wider
adapter duplication remain investigation items, not asserted defects or
authorization for a rewrite.


## Corrected implementation validation

Full Python 3.13 suite: **6334 passed, 25 skipped**, coverage **92.29%**
(85% gate), 313.16 seconds. Documentation/overlay checks: **56 passed**; Ruff,
mypy, compileall, strict MkDocs, all **37** OpenSpec validations, diff checks
and committed-range gitleaks passed. Independent read-only technical/privacy
review approved runtime/contract SHA `9cebc3841091c285ee9b6a592ac3f0abcd865446`,
ran **205** focused tests and separately demonstrated that all three acquisition
regressions fail against the original function. This is agent review, not human
acceptance or permission to access data. Final delivery metadata and remote CI
are recorded in the draft implementation PR.

## Dependency-audit correction after integration

The post-integration CI on `36cc84720a8aaf2a375919d0edc50e2fa34c00a2` and
main `bcdafacf47f0047363889b9623c24db0e1e55e9f` failed the unchanged dependency
audit: `trino 0.338.0 -> orjson 3.13.0` matched PYSEC-2026-4403, 4404, 4405 and
4406. The [primary disclosure](https://blog.trailofbits.com/2026/12/10/unpatched-critical-vulnerabilities-in-orjson/)
reports no patched upstream release at this investigation point. Trino's JSON
decoder is reached before application validation; this does not assert that
every reported exploit is reachable in this project.

The owner explicitly authorized the bounded remediation: both `trino` and `all`
extras now accept `trino>=0.330.0,<0.336.0` and `requests>=2.32.4`. The lock
changes only Trino 0.338.0 to 0.335.0 and removes orjson. All other package pins,
including Requests 2.34.2, are retained. The explicit Requests floor preserves the
transport security constraint for fresh unlocked installs too. There is no
import shim, audit exclusion or new source access.

The 0.335.0 client uses standard-library JSON. The temporary cap removes later
upstream impersonation, spool/heartbeat, NUMBER, typing-marker and codec-fallback
changes; the project's existing fixed-user, read-only adapters retain their
own policy. Compatibility still requires the auth, driver, SQL, temporal,
budget, configured-capture and installed-artifact gates, not just resolution.
See the [reviewed dependency profiles](../reference/dependency-compatibility.md).
The now-explicit optional Requests version is included in normalized manifest
evidence; the base installation remains independent of this extra.

Four new regressions failed before the change and passed after it: both extra
ranges, the locked graph and the actual installed JSON backend. The backend
regression retains distinct fictional colliding keys, accepts an ordinary
response and rejects malformed JSON. No native memory-corruption payload is
executed. Matching OpenSpec and baseline define the temporary boundary. Final
full-suite, dependency audit, exact-SHA review and remote CI results are recorded
in PR #748; earlier evidence above retains its original source identity.

Independent review found a further downgrade compatibility defect: Trino 0.335
shares one non-thread-safe Zstandard decompressor between spooled results. A
safe Python spy confirmed overlapping use by two actual-driver queries without
executing concurrent native decompression. The shared connection boundary now
negotiates only plain JSON when the driver exposes its spooling encoding
capability. Pre-spooling 0.330/0.331 clients receive no unsupported option;
existing query concurrency, SQL and budgets remain unchanged. A real-driver,
offline concurrent regression verifies the JSON header and decoded results with
a forbidden compressed-decoder spy. This addresses conforming negotiated
responses, not malicious backend protocol violations or a hard memory/wire cap.

Full-suite validation also identified the expected additive `requests` entry in
the normalized manifest contract fixture. That single key is explicitly reviewed
and updated; fixture structure, signatures and all other fixture files remain
unchanged. The failed candidate run is retained separately from final evidence.
