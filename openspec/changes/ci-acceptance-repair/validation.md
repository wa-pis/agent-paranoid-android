# CI repair evidence

## Initial exact-commit failures

Commit `f0dfd39c62c0a87acb460047b24412cc3f4d6337` was checked using
workflow dispatch on the existing branch; no images or releases were published.

- [CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48251281346):
  dependency audit, minimum profiling and the query-mode Trino example failed.
- [Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48251286136):
  eight reviewed historical generic-detector false positives.
- [Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48251294962):
  all builds requested a Debian package revision no longer available.
- [Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48251290349):
  passed.

## Reproduction and corrections

An isolated native Linux ARM64 Python 3.11 container reproduced DuckDB 2.0.1's
`Modifying the temp_directory has been disabled by configuration` failure.
Setting both options in the constructor depends on native option iteration
order. Scratch is now configured on an empty connection with extension loading
and Python replacements disabled. External access is then disabled before any
digest registration, consumption or query. Initialization failure is still
value-free and closes the connection and private scratch directory.

The exact minimum profiling profile (DuckDB 2.0.1, PyArrow 15.0.0, NumPy 1.26.4,
Pydantic 2.7.0) passed all **33 tests** in native Linux ARM64, including actual
spill, interruption, cancellation and cleanup checks. An AMD64 run under local
QEMU crashed while importing DuckDB; it is not acceptance evidence. Native
AMD64 acceptance remains the GitHub Actions minimum-profile job.

The lock update changes only msgpack, certifi, filelock, opentelemetry-api,
PyJWT and urllib3. The all-extras hash-locked pip-audit export reported no known
vulnerabilities after the refresh; no advisory was ignored.

Gitleaks 8.24.3, the same version as the remote action, scanned all **1506
commits** with redacted reporting and no findings after the eight precise
fingerprint exceptions. They cover file SHA-256 digests, a deliberately
constructed synthetic test string and prose. No path, rule or commit range was
excluded. Existing inventory and benchmark files remain historical snapshots;
they do not fingerprint this repair or constitute an independent audit.

PCRE2 installation selects the available Bookworm revision and explicitly
checks the existing fixed floor. The first repaired build then reached Trivy,
which reported fixed issues in apt, libpam-modules, libssl3, libzstd1, openssl,
perl-base and zlib1g. Builds now apply available Bookworm updates to all installed
base packages. No scanner exclusions were added. Both database query
examples now assert policy 1.1; the Trino integration test already expects it.

## Final acceptance

The local release gate passed, including lint, strict typing, coverage, license
policy, dependency compatibility, schema freshness and quickstart. Strict
OpenSpec validation passed all 42 items. Exact-commit remote reruns must pass
before acceptance.
Remote results are recorded after pushing this repair. No release, tag,
deployment or publication is authorized by this validation record.

Commit `cfd184e8cbb3a09bf10c63528f6c6218920e732e` passed the remote
minimum-profiling job on native Linux AMD64, live Trino integration, CodeQL,
secret-history scanning and documentation. Container builds and health checks
passed before Trivy exposed the remaining base-package issues. Container
acceptance remains pending the subsequent system-package update.

The full Python matrix exposed the same constructor-order problem in the two
benchmark-only connections (`streaming_generation` and
`benchmark_distinct_tracking`). Both now disable access immediately after
configuring scratch. Regression checks query the actual native access setting
before registering the synthetic Arrow stream; no benchmark data is read
before isolation. Historical benchmark measurements remain unchanged.
