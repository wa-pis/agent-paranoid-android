# Installation

English · [Русский](../ru/getting-started/installation.md)

Stable `1.8.2` is the recommended default.

Stable `1.9.0` is being prepared locally; it is not published or installable from the public index. See [preparation status](../1.9.0-release-status.md). Keep the stable 1.8.2 installation pins below.

Candidate `1.9.0rc3` is published with verified public packages and images. See
[its status](../1.9.0rc3-release-status.md), [release notes](../release-notes-1.9.0rc3.md)
and [evidence](../release-evidence-1.9.0rc3.md). Evaluate it in a separate
environment with the [exact candidate pins](#candidate-evaluation) below.
Default installation remains on 1.8.2; documentation has separate acceptance.

Candidate `1.9.0rc2` is published with verified public packages and images;
its [status](../1.9.0rc2-release-status.md) and
[release evidence](../release-evidence-1.9.0rc2.md) retain that earlier
candidate’s own identities. Later documentation revisions have separate acceptance.
Candidate `1.9.0rc1` is published with verified public artifacts; see its
[status](../1.9.0rc1-release-status.md). The default installation commands below
continue to use stable `1.8.2`.

The stable package is published and its public artifacts are verified.
See [1.8.2 release status](../1.8.2-release-status.md) for exact identities. The
[first accepted documentation checkpoint, C1 (`e6269d2`)](../release-evidence-1.8.2.md#first-accepted-documentation-checkpoint-c1)
passed separate publication and verification. Later revisions require their own checks.

Candidate `1.8.2rc2` is published with publicly verified artifacts.
See [its status](../1.8.2rc2-release-status.md) for exact identities and
post-publication documentation verification; evaluate it separately.

## Requirements

- Python 3.11 or newer
- enough local disk space for the requested output
- a dedicated working directory for inputs and generated artifacts

The supported CI matrix covers CPython 3.11, 3.12, 3.13, 3.14, and 3.15. Python 3.11
remains the minimum so users can adopt newer interpreters without forcing
existing environments to upgrade. The notice and release-gate rules for
changing this matrix are defined in
[Runtime And Integration Support](../reference/support-policy.md).

Read the
[migration notes](../reference/generation-contract-migration.md) before
regenerating existing fixtures.

## Install From PyPI

The stable release is `1.8.2`. Its public package verification passed;
see [publication status](../1.8.2-release-status.md).

Streaming CSV generation needs only the base package. The optional `profiling`
extra supplies DuckDB/Arrow for exact input distinct counting above the
in-memory threshold; it does not select a generation engine. See
[Parallel Generation And Streaming CSV](../how-to/parallel-generation.md).

Create an isolated environment:

### macOS and Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install "agent-paranoid-android==1.8.2"
```

The base package supports CSV, JSON, and deterministic PostgreSQL SQL export.
Add only the source and format integrations you need:

```bash
python3 -m pip install "agent-paranoid-android[parquet]==1.8.2"
python3 -m pip install "agent-paranoid-android[profiling]==1.8.2"
python3 -m pip install "agent-paranoid-android[mcp]==1.8.2"
python3 -m pip install "agent-paranoid-android[mcp,trino]==1.8.2"
python3 -m pip install "agent-paranoid-android[postgres]==1.8.2"
python3 -m pip install "agent-paranoid-android[openai]==1.8.2"
python3 -m pip install "agent-paranoid-android[gigachat]==1.8.2"
```

Dependency footprint budgets live in [Dependency Compatibility](../reference/dependency-compatibility.md#installation-footprint).

The `all` extra remains available for development, demos, and container builds.
It is not the recommended user installation. Use
`test-data-agent doctor --require-extra all` to verify that full environment.

The experimental GigaChat adapter is retained in `1.8.2` through its
explicit `gigachat` extra. Follow
[Use The GigaChat Advisor](../how-to/gigachat.md) for authentication, mandatory
TLS verification, and the review-first workflow. The default provider remains
OpenAI.

<a id="accepted-candidate-baseline"></a>

Stable `1.8.2` is the recommended default. Add an optional extra to the same
exact stable pin only when needed.

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install "agent-paranoid-android==1.8.2"
```

Run the self-contained environment check:

```bash
test-data-agent doctor
```

Expected final lines:

```text
quickstart smoke: ok
doctor passed
```

`doctor` uses a temporary fictional fixture and makes no external calls.
Use `doctor --require-extra parquet` (or another installed extra) for an offline
capability check. See [Troubleshooting](../operations/troubleshooting.md) for
individual checks and [CLI automation](../reference/cli-automation.md) for JSON
output.

<a id="install-for-development"></a>

For development setup use [Contributing](https://github.com/wa-pis/agent-paranoid-android/blob/main/CONTRIBUTING.md).
For documentation builds use [Publishing Documentation](../development/documentation.md).
Shell completion has its own [reference](../reference/shell-completion.md).

## Confirm The Installed Version

```bash
python3 -c "import test_data_agent; print(test_data_agent.__version__)"
```

The package name is `agent-paranoid-android`. The command remains
`test-data-agent`.

## Next Step

Use [First CSV Dataset](first-csv.md) for one table,
[Related Tables](related-tables.md) for a folder containing one CSV per table,
or [Profile PostgreSQL](../how-to/postgresql.md) for an allowlisted database.

## Candidate Evaluation

Stable 1.8.2 is the publicly verified recommended release. To evaluate the
[published candidate](../1.9.0rc3-release-status.md), choose one exact
installation in a separate environment:

```bash
python3 -m pip install "agent-paranoid-android==1.9.0rc3"
python3 -m pip install "agent-paranoid-android[parquet]==1.9.0rc3"
python3 -m pip install "agent-paranoid-android[mcp]==1.9.0rc3"
python3 -m pip install "agent-paranoid-android[mcp,trino]==1.9.0rc3"
python3 -m pip install "agent-paranoid-android[openai]==1.9.0rc3"
python3 -m pip install "agent-paranoid-android[gigachat]==1.9.0rc3"
```

These are alternative profiles, not sequential setup steps. The candidate does
not authorize source-row access or replace specification and dataset approval.
