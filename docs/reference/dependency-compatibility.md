# Dependency Compatibility

Dependency versions can change parsing, generated values, serialization, SQL
policy, or validation without changing this package. The release evidence
therefore distinguishes a **minimum candidate** profile from the **latest
tested** lock. A profile is supported only after its CI job passes; declaring a
range in package metadata alone is not compatibility evidence.

## Semantic Dependency Inventory

| Dependency | Surface affected | Base or extra |
| --- | --- | --- |
| Faker | Seeded semantic values and locale behavior | Base |
| Pydantic | `DatasetSpec`, profile, manifest, and report parsing/validation | Base |
| PyYAML | YAML spec and business-rule parsing | Base |
| PyArrow | Parquet reading, writing, schema conversion and bounded distinct handoff | `parquet`, `profiling` |
| DuckDB | Exact CSV distinct tracking above the in-memory threshold | `profiling` |
| MCP | Generator and Trino transport schemas | `mcp` |
| sqlglot | Read-only SQL parsing and policy enforcement | `postgres`, `trino` |
| Trino client | Connection construction and bounded query execution | `trino` |
| Requests | Trino HTTP transport and its security floor | `trino` |
| OpenAI | Optional advisor-provider request/response transport | `openai` |
| GigaChat | Optional advisor-provider request/response transport | `gigachat` |
| Psycopg | Read-only PostgreSQL connection boundary | `postgres` |

Transitive packages are recorded by the lock and supply-chain evidence, but do
not receive an independent support promise unless they affect one of these
contract surfaces directly.

## Profiles

Minimum candidates match the lower bounds in `pyproject.toml`. Latest versions
are the versions in the reviewed `uv.lock` and
`.github/dependency-compatibility.toml`. The historical profile was exercised by
the [1.7.0rc1 exact-source gate](../release-evidence-1.7.0rc1.md); the GigaChat
0.2.4 update separately passes offline SDK transport and provider contract checks.
“Latest tested” names that locked profile, not the newest packages on PyPI.
The later installed feedback replay records its separately resolved environment;
it does not replace the reviewed lock or minimum profiles.

| Profile | Python | Direct dependency set |
| --- | --- | --- |
| `base-minimum` | 3.11 | Faker 25.0.0; Pydantic 2.7.0; PyYAML 6.0.0 |
| `parquet-minimum` | 3.11 | Base minimum; PyArrow 15.0.0 |
| `profiling-minimum` (stable 1.8.1) | 3.11 | Base minimum; PyArrow 15.0.0; DuckDB 2.0.1 |
| `mcp-minimum` | 3.11 | Faker 25.0.0; Pydantic 2.11.0; PyYAML 6.0.0; MCP 1.28.1 |
| `trino-minimum` | 3.11 | Base minimum; sqlglot 30.0.0; Trino 0.330.0; Requests 2.32.4 |
| `openai-minimum` | 3.11 | Base minimum; OpenAI 2.46.0 |
| `gigachat-minimum` | 3.11 | Base minimum; GigaChat 0.2.3 |
| `postgres-minimum` | 3.11 | Base minimum; Psycopg 3.2.0; sqlglot 30.0.0 |
| `latest-all` | 3.11–3.15 | Faker 40.35.0; Pydantic 2.14.3; PyYAML 6.0.3; PyArrow 26.0.1; DuckDB 2.0.1 (stable 1.8.1 profiling extension); MCP 2.2.0; sqlglot 30.13.0; Trino 0.335.0; Requests 2.34.2; OpenAI 3.18.0; GigaChat 0.2.4; Psycopg 3.3.4 |

MCP 1.28.1 requires Pydantic 2.11.0, so its minimum profile cannot reuse the
base Pydantic 2.7.0 candidate. The minimum profiles otherwise isolate one
optional extra at a time. `latest-all` tests the locked dependency set across
every supported Python version. The CI matrix installs these profiles without
silently upgrading minimum candidates and runs the contract tests relevant to
each surface.

## Contract Coverage

The minimum profiles run focused contracts instead of the full locked suite:

| Profile | Required behavior | CI contract |
| --- | --- | --- |
| `base-minimum` | Deterministic generation and validation; Pydantic JSON and PyYAML parsing | `tests/test_io_workflows.py`, `tests/test_business_rules.py` |
| `parquet-minimum` | Parquet serialization and loading | `tests/test_io_commands.py` |
| `profiling-minimum` (stable 1.8.1) | Bounded exact distinct tracking and private temporary files | `tests/test_duckdb_profiling.py`, `tests/test_duckdb_distinct_security.py` |
| `mcp-minimum` | Generator and Trino MCP transport schemas and real bounded stdio | `tests/test_mcp_generator_transport.py`, `tests/test_mcp_trino_transport.py`, `tests/test_mcp_sdk_roundtrip.py` |
| `trino-minimum` | SQL policy and Trino client construction | `tests/test_mcp_trino_server.py` |
| `openai-minimum` | Provider request, response, and error contracts | `tests/test_openai_provider.py` |
| `gigachat-minimum` | Provider request, response, TLS, authentication, and error contracts | `tests/test_gigachat_provider.py` |
| `postgres-minimum` | Read-only connection, SQL query policy, allowlists, budgets, and profile normalization | `tests/test_postgres_config.py`, `tests/test_postgres_client.py`, `tests/test_postgres_query_builders.py`, `tests/test_postgres_profiler.py`, `tests/test_sql_query_source.py` |

The `latest-all` quality matrix runs the complete test suite on every
supported Python version. A minimum profile must not be replaced by a resolver
check alone: its behavior contract must also pass in the isolated environment.

## Reproducibility Guarantees

MCP 2.2.0 was selected for compatibility testing on 2026-09-23. The shared
adapter supports both SDK server APIs while preserving wire aliases and the
per-request budget. SDK 2 unexpected tool exceptions produce the fixed
`Tool execution failed` message before SDK logging; validation errors remain
redacted. This does not add row-returning tools or relax transport limits.

| Scope | Guarantee |
| --- | --- |
| Same environment | Reusing the recorded package, Python, dependencies, locale, serializer, spec, rules, and seed provides the logical reproducibility baseline. Recorded artifact digests can verify an exact repeat. |
| Same package version | Logical behavior is supported only on dependency profiles that pass CI. Different Python, dependency, locale, or serializer versions may change generated values, ordering, and bytes. |
| Cross-version | DatasetSpec compatibility follows its schema-version policy, but generated values, ordering, and byte identity are not guaranteed. Package release notes describe intentional semantic changes. |

The manifest records the environment evidence needed to compare runs. Its
`byte_identical_across_versions: false` field is normative: a seed is not a
cross-version snapshot promise. `normalized_dependencies` uses canonical
lowercase distribution names and includes installed optional integrations;
`normalized_dependencies_sha256` fingerprints that map. The legacy
`dependencies` fields remain for additive manifest compatibility.

## Support Rules

- Same package, Python, dependency, locale, serializer, spec, rules, and seed
  provide the logical reproducibility baseline recorded in the manifest.
- Byte identity is checked only where an artifact digest is recorded; it is not
  promised across Python, package, dependency, locale, or serializer changes.
- A dependency update that changes parsing, generation, SQL policy, or
  validation semantics requires review, compatibility evidence, and a package
  release.
- MCP accepts `<3` after migration of server, JSON-RPC and context handling;
  OpenAI accepts `<4` with 2.46.0 minimum and 3.18.0 latest coverage.
  No new upper major bound is implied for Faker, Pydantic, PyYAML,
  PyArrow, sqlglot, or Requests until minimum/latest matrix evidence justifies it.
- Trino temporarily accepts `>=0.330.0,<0.336.0`. The reviewed 0.335.0 client
  uses Python standard-library `json`, avoiding the `orjson` dependency affected
  by four security alerts. Trino 0.336.0 and later remain unsupported until that
  dependency remediation and compatibility review are complete. Direct
  `requests>=2.32.4` in the `trino` and `all` extras preserves the HTTP transport
  security floor while the client is capped; the lock retains Requests 2.34.2.
  Spooling-capable clients negotiate uncompressed `json` results to avoid the
  older client's shared non-thread-safe Zstandard decoder. Pre-spooling clients
  receive no unsupported encoding option; the existing query concurrency and
  resource budgets are retained. This does not certify malicious backend
  protocol handling or a hard wire/memory bound.
- GigaChat accepts `>=0.2.3,<0.2.5` after offline SDK contract checks for 0.2.4.
  Its SDK changed the chat API between 0.2.1 and 0.2.3; the 0.2.3 minimum
  remains, and each later release needs a compatibility review.
- A failing profile is unsupported until fixed or explicitly removed from the
  documented range with release notes.

The lockfile is evidence for the latest profile, not a promise that unrelated
future dependency versions are compatible.

The release gate treats `.github/dependency-compatibility.toml` as the reviewed
machine-readable record. It rejects runtime dependencies missing from that
inventory, lower-bound or lockfile drift, CI profiles that lose their minimum
constraints, undocumented reviewed versions, and incomplete or incorrectly
hashed dependency evidence in a generated manifest.

## Upper-Bound Decisions

| Dependency | Decision | Evidence |
| --- | --- | --- |
| MCP | Accept `<3.0.0` | MCP 2.2.0 transport contracts cover byte budgets, redaction and request context; MCP 1.28.1 remains the minimum. |
| OpenAI | Accept `<4.0.0` | OpenAI 3.18.0 evaluated with offline real-SDK HTTP transport, provider privacy contracts and doctor checks; 2.46.0 minimum retained. |
| GigaChat | Accept `<0.2.5` | The adapter retains the 0.2.3 minimum and checks the 0.2.4 `chat.create` contract with offline SDK transport; earlier 0.2.x releases use an incompatible call shape. |
| DuckDB | Accept `>=2.0.1,<3.0.0` for the stable 1.8.1 `profiling` extra | Exact-count equivalence, private temporary files, deadlines and missing-extra checks cover the native handoff. |
| Trino | Temporarily accept `>=0.330.0,<0.336.0` | Reviewed 0.335.0 uses standard-library `json`; the cap avoids four `orjson` security alerts while retaining the direct Requests security floor. Later clients require remediation and compatibility review. |
| Faker, Pydantic, PyYAML, PyArrow, sqlglot, Requests, Psycopg | Add no upper bound | The minimum/latest profiles prove the documented candidates, but do not prove that a future major is incompatible. |

A newly discovered incompatibility must first be reproduced by a focused
contract test. Narrowing a range then requires a user-facing changelog entry
and a package release; an unreviewed speculative bound is not accepted.

## Installation Footprint

The CI dependency ceilings are intentionally small enough to catch accidental
growth:

| Profile | Capability | Maximum installed distributions |
| --- | --- | ---: |
| base | CSV and JSON | 10 |
| `parquet` | Parquet files | 11 |
| `profiling` (stable 1.8.1) | Exact CSV distinct tracking with DuckDB and Arrow | 12 |
| `mcp` | Generator MCP server | 35 |
| `openai` | Optional structured-output advisor | 20 |
| `gigachat` | Experimental GigaChat advisor | 20 |
| `trino` | Trino client and safe SQL parser | 25 |
| `postgres` | Read-only PostgreSQL profiling driver | 12 |

These are regression budgets, not a guarantee that every platform installs the
same count. `PyArrow` is the largest optional wheel. Install `profiling` only
when the bounded DuckDB distinct backend is needed; it is not required by
parallel generation or streaming CSV export. Install the
[stable release](../1.8.2-release-status.md) after publication is verified with
`pip install 'agent-paranoid-android[profiling]==1.8.2'`; the published 1.7.1
wheel does not include it. The released `parquet` extra remains available
independently.

Python 3.15 compatibility evidence is recorded in the `python-315-support`
OpenSpec change. The locked
profile uses Pydantic 2.14.3 and PyArrow 26.0.1 while retaining the existing
Python 3.11 minimum profiles and runtime dependency ranges.

The locked development profile uses pip-api 0.0.35 so pip-audit can run on
Python 3.15 without the removed `sre_constants` module.
