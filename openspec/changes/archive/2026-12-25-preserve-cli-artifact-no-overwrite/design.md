# Keep publication permission explicit at CLI boundaries

Pass the owning handler's existing overwrite choice to the final writer,
alongside its budget, without restarting deadlines or changing privacy,
source-access or output-size policy.

| CLI route | Publication owner |
| --- | --- |
| `infer-spec` JSON/YAML/YML | inference workflow → spec writer |
| `profile-csv` | CSV profile helper → profile writer |
| `profile-example`, alias `profile-csv-folder` | folder profile helper → JSON writer |
| `profile-postgres` | profile writer |
| `profile-query`, both adapters | profile writer |
| `discover-relationships` | atomic binary writer |
| `export-postgres-sql` | SQL exporter → atomic binary writer |

The CSV/folder profile helpers and SQL exporter gain keyword-only
`overwrite=True`, preserving their omitted-argument replacement behavior.
Only CLI handlers supply their default `False`. Supported package-root
exports, parser signatures, artifact schemas and activation patches are
unchanged.

The existing no-overwrite writer uses a hard-link installation that refuses
a competing destination even after its final userspace check. Retain its
cleanup and sanitized parent-descriptor error conversion. Explicit overwrite
keeps existing replacement and identity-aware budget rollback; no stronger
compare-and-swap behavior is promised for authorized replacement.

Tests run real CLI dispatch and filesystem installation. Each of eleven
variants has an uncontended byte control and races after CLI preflight and
immediately before actual link/replace, with both permission choices. Check
competing inode/bytes, input identity/bytes, sanitized failures and cleanup.
CSV/folder profiling, inference, discovery and SQL rendering run normally.
SQL profiles use independently authored fictional aggregates and a driver
that fails on attempted connection. No live database is used.
