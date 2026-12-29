# Change: bounded local PostgreSQL DDL metadata import

## Why

Schema-only users need reviewable multi-table generation recipes without source
rows, a database connection, SQL execution or an AI provider. This unreleased
1.9 proposal follows ADR-0002/0003/0004/0008/0015 and changes no accepted decision.

## What changes

Add `import-postgres-ddl INPUT --count N --seed N --output SPEC.json`. Import
only one bounded UTF-8 local file; save an unapproved DatasetSpec, never rows.
Use a deliberately restricted token grammar and existing models, rules, safety,
file capture and atomic no-overwrite publication. No dependency, package-root
Python export, MCP tool, release version, source access or activation changes.

The first subset accepts unqualified ASCII unquoted identifiers; CREATE TABLE;
INTEGER/INT/SMALLINT/BIGINT, REAL/DOUBLE PRECISION, NUMERIC(p,s)/DECIMAL(p,s),
VARCHAR(n)/TEXT, BOOLEAN, DATE and TIMESTAMP WITHOUT TIME ZONE; explicit NOT NULL
on non-key columns; single-column integer primary keys and matching integer
foreign keys; inclusive numeric CHECK comparisons joined by AND. Named
constraints are allowed, with names validated and then omitted as labels.
UNIQUE on the same primary-key column is redundant and preserved by that key;
standalone UNIQUE and composite keys are refused because DatasetSpec cannot
represent their independent enforcement. Nullable columns are refused because
SQL empty-string/null semantics differ from the existing scalar validator.

Reject every unsupported token/construct, including SQL statements other than
CREATE TABLE, quoted/schema-qualified names, DEFAULT/identity/serial, string
literals, enums, functions, arbitrary expressions, deferrability/cascades,
inheritance/partitioning and indexes. Never silently drop a constraint. Only
acyclic references to a declared primary key with matching integer type are
admitted. No inference of business relationships beyond explicit foreign keys.

## Safety and verification

One cooperative budget spans bounded bytes/tokens/nesting/tables/columns,
parsing, mapping, shared safety checks and publication. Diagnostics use fixed
codes without SQL excerpts, literals, names, paths or nested exception contexts.
Unknown semantics remain unknown. Synthetic defaults and narrowed generation
ranges are reported as assumptions, not source distributions. Sensitive names or
bounds fail existing safety policy without inventing `numeric_measure`.

Executable acceptance includes deterministic multi-table generation and saved
CSV validation; checks for PK/FK/DECIMAL and tampered bounds; malformed and
unsupported syntax; resource/deadline limits; no provider/database execution;
non-regular/changing input and no-overwrite/output-alias refusal; safe human,
JSON and debug errors. Independent exact-SHA review and CI remain delivery gates.

## Review-only admission and final privacy

Import success never certifies later generation. DECIMAL candidates expose
`decimal_generation_privacy_may_refuse` in metadata and a human CLI warning:
endpoint admission cannot prove sampled interior values safe. The existing
unconditional generation privacy check can reject a seeded candidate without
publishing a bundle. No numeric_measure is inferred. Argument parsing is also
value-free for this command, including root/subcommand flags, malformed numeric
options and unknown/excess arguments; other command parser contracts remain.
