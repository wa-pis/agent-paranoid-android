# Agent Paranoid Android

[![PyPI](https://img.shields.io/pypi/v/agent-paranoid-android.svg)](https://pypi.org/project/agent-paranoid-android/) [![CI](https://github.com/wa-pis/agent-paranoid-android/actions/workflows/ci.yml/badge.svg)](https://github.com/wa-pis/agent-paranoid-android/actions/workflows/ci.yml) [![Documentation](https://img.shields.io/badge/docs-GitHub%20Pages-blue.svg)](https://wa-pis.github.io/agent-paranoid-android/) [![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/wa-pis/agent-paranoid-android/badge)](https://scorecard.dev/viewer/?uri=github.com/wa-pis/agent-paranoid-android) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Deterministic synthetic test data from CSV and database metadata, without
copying source rows. Use the CLI or Python library to profile structure, review
a `DatasetSpec`, generate reproducible datasets, and validate the result.

Stable `1.9.0` is being prepared locally from the accepted RC3 runtime. It is not published or recommended. See the [preparation status](docs/1.9.0-release-status.md), [scope](docs/release-notes-1.9.0.md) and [acceptance checklist](docs/release-evidence-1.9.0.md). Stable publication requires a separate owner decision.

Stable `1.8.2` is the recommended release. See [publication status](docs/1.8.2-release-status.md) before installing; if publication is pending, use the verified stable release listed there.

Candidate `1.9.0rc3` is published with verified public packages and images; its [status](docs/1.9.0rc3-release-status.md), [release notes](docs/release-notes-1.9.0rc3.md) and [evidence](docs/release-evidence-1.9.0rc3.md) bind the release-documentation guard correction to exact source and actual checks. Candidate `1.9.0rc2` is published with verified public packages and images; see its [status](docs/1.9.0rc2-release-status.md), [release notes](docs/release-notes-1.9.0rc2.md) and [evidence](docs/release-evidence-1.9.0rc2.md). Later documentation revisions have their own acceptance. Stable `1.8.2` remains recommended.

Read the [documentation](https://wa-pis.github.io/agent-paranoid-android/)
for task guides, [offline downloads](docs/downloads.md), and
[versioned documentation](docs/versions.md). Historical evidence lives in
[History And Maintenance](docs/history.md).

See the [source/output matrix](docs/reference/source-output-matrix.md) for the common reviewed DatasetSpec, field types, settings and business-rule contract.

Try the [three-table CSV and ETL example](examples/relational_csv/README.md).
Review [performance evidence](docs/operations/performance.md) and its measured source boundaries before planning larger workloads.

[Русская документация](docs/ru/index.md)

## Install And Try It

Python 3.11 or newer is required.

After publication is verified, install the exact stable release:

```bash
python3 -m pip install "agent-paranoid-android==1.8.2"
test-data-agent demo --output out/demo
```

The offline demo uses a bundled fictional fixture and needs no checkout,
network, database, or AI provider. A successful run reports:

```text
Generated synthetic dataset: out/demo | rows: customers=12 | seed: 20260801 | validation: passed | source rows copied: no
```

The output contains synthetic CSV data, a safe profile, the effective
`DatasetSpec`, a validation report, and a generation manifest. The demo has no
relationship or business-rule evidence, so it makes no claim about preserving
those properties.

## Start With Your Data

| Source | Start here |
| --- | --- |
| One CSV file | [First CSV Dataset](https://wa-pis.github.io/agent-paranoid-android/getting-started/first-csv/) |
| PostgreSQL | [PostgreSQL Workflow](https://wa-pis.github.io/agent-paranoid-android/how-to/postgresql/) |
| Trino | [Trino Workflow](https://wa-pis.github.io/agent-paranoid-android/how-to/trino/) |
| Existing `DatasetSpec` | [Profiles And Specs](https://wa-pis.github.io/agent-paranoid-android/concepts/profiles-and-specs/) |
| JSON Schema (1.9.0rc1 candidate) | [Review-only import](docs/reference/cli.md#import-json-schema-local-unreleased) |

CSV and JSON workflows are included in the base package. Install optional
database, Parquet, MCP, or AI support only when you need it; see
[Installation](https://wa-pis.github.io/agent-paranoid-android/getting-started/installation/).

## Guarantees And Limits

- An explicit seed makes generation reproducible under the recorded package,
  dependency, locale, and serializer environment.
- Source rows are never copied into generated output. Exact source literals are
  replaced by default; a field-scoped allowlist can retain only reviewed,
  bounded, non-sensitive business enums or constants in approved local
  destinations.
- Database profiling is read-only, allowlisted, and resource-bounded. It does
  not expose arbitrary unrestricted SQL.
- AI providers are optional. They receive safe metadata, cannot approve a
  specification, and cannot generate data directly.
- Human review remains required for ambiguous identifiers, free text, inferred
  relationships, and organization-specific privacy policy.

The project does not certify statistical anonymity, protection from every
re-identification attack, or cross-environment byte identity.

Stable `1.6.0` introduced the accepted RC1–RC5 generation, validation and business-rule
changes. Read the [migration notes](docs/reference/generation-contract-migration.md)
before regenerating existing fixtures.

## Choose A Guide

- [Review The Output](https://wa-pis.github.io/agent-paranoid-android/getting-started/review-output/)
- [Related Tables](https://wa-pis.github.io/agent-paranoid-android/getting-started/related-tables/)
- [Safety Model](https://wa-pis.github.io/agent-paranoid-android/concepts/safety-model/)
- [CLI Command Index](https://wa-pis.github.io/agent-paranoid-android/reference/cli/)
- [Troubleshooting](https://wa-pis.github.io/agent-paranoid-android/operations/troubleshooting/)

## Development

For selective replacement and preservation, use
[Transform Local Data](docs/how-to/transformation.md). Registration grants no
dataset permission: preservation requires exact local approval, which agents
cannot issue. Ordinary generation remains source-free. Stable `1.8.2` retains [capacity forecasts and bounded parallel generation](docs/how-to/dataset-capacity.md); see [publication status](docs/1.8.2-release-status.md).

```bash
python3 -m pip install "uv==0.11.23"
uv sync --frozen --all-extras --no-install-project
uv sync --frozen --all-extras --no-editable --no-build-isolation
uv run --no-sync scripts/check_release.sh
```

See [Contributing](CONTRIBUTING.md), [Support](SUPPORT.md),
[Governance](GOVERNANCE.md), [Code Of Conduct](CODE_OF_CONDUCT.md),
[Security Policy](SECURITY.md), [Changelog](CHANGELOG.md), and
[License](LICENSE). Releases use PyPI Trusted Publishing with verified wheels
and source distributions, checksums, SBOMs, and GitHub attestations.

## AI-Assisted Development

AI-assisted changes require human review and tests; never send production data,
raw PII, credentials, or tokens to AI. The name nods to Radiohead's "Paranoid
Android"; this project is unaffiliated.

Agents can use the portable [project workflow map](.agents/skills/agent-paranoid-android-usage/SKILL.md)
and [selective-transformation guide](.agents/skills/agent-paranoid-android-transformation/SKILL.md).
These skills work offline with installed command help; they do not grant
permissions or enable unfinished features. Agents that do not discover `.agents/skills`
automatically can load either `SKILL.md` directly. Both are also included in
the installed wheel under `test_data_agent/skills`; find that directory with:

```bash
python -c 'from importlib.resources import files; print(files("test_data_agent").joinpath("skills"))'
```

Point the agent at the selected skill directory using its own configuration;
installing this package does not silently register skills with other agents.

Business rules can travel in `DatasetSpec.business_rules` across Python, CLI, MCP,
approved agent workspaces and every output format. DECIMAL formulas and aggregate mappings
use exact arithmetic with one target-scale HALF_UP rounding. See
[business rules](docs/how-to/business-rules.md) and the
[source/output contract](docs/reference/source-output-matrix.md).

Reviewed [relational scenarios](docs/concepts/relational-synthesis-contract.md#explicit-relational-scenarios-unreleased)
can specify exact synthetic missing-parent counts and generated parent fan-out
in DatasetSpec (1.7.0rc1); expected invalid references remain explicitly invalid.
