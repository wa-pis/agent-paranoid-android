# postgresql-ddl-import Specification

## Purpose
Record the reviewed contract for bounded local PostgreSQL DDL metadata import
into an unapproved DatasetSpec, included in published candidates 1.9.0rc1 and 1.9.0rc2.
Stable 1.8.2 does not include this command. Exact-source package and public-artifact
acceptance are recorded in `docs/release-evidence-1.9.0rc1.md` and
`docs/release-evidence-1.9.0rc2.md`; baseline
reconciliation and release acceptance remain separate decisions.

## Requirements

### Requirement: Bounded local metadata-only PostgreSQL DDL subset

The importer SHALL parse only its documented CREATE TABLE subset from bounded
local UTF-8 bytes and produce an unapproved typed DatasetSpec. It SHALL NOT
execute SQL, access databases/providers, generate rows or follow references to
other files. Explicit seed and row count SHALL determine synthetic assumptions.

#### Scenario: Explicit relational schema
- **GIVEN** admitted non-null scalar tables, single-column integer primary keys,
  matching acyclic foreign keys and inclusive numeric CHECK constraints
- **WHEN** import receives explicit admitted count and seed
- **THEN** all admitted constraints have existing executable DatasetSpec semantics
- **AND** synthetic ranges, scalar coercion and unknown semantics are disclosed
- **AND** the candidate is not certified to generate successfully: DECIMAL
  candidates expose `decimal_generation_privacy_may_refuse` and a human warning.

#### Scenario: Safe endpoints do not certify interior DECIMAL privacy
- **GIVEN** a DECIMAL candidate whose endpoints pass admission but a seeded
  interior value triggers the existing unconditional generation privacy check
- **WHEN** separate generation is requested after import
- **THEN** generation refuses without publishing a bundle
- **AND** the importer neither infers numeric_measure nor weakens final safety.

#### Scenario: Unrepresentable constraints
- **GIVEN** independent UNIQUE, composite keys, nullable columns, unsupported
  syntax or other SQL statements
- **WHEN** import is requested
- **THEN** the complete input is refused without silently dropping assertions
- **AND** no candidate or partial artifact is returned.

### Requirement: Shared safety and bounded diagnostics

One original deadline SHALL span capture, tokenization, mapping, shared safety
and publication. Fixed and inherited input/token/name/number/depth/table/column
limits SHALL reject before uncontrolled allocation. Failures SHALL omit source
text, identifiers, literals, paths, credentials and nested backend exceptions.

#### Scenario: Admission or safety failure
- **GIVEN** malformed, unsupported, oversized, sensitive or expired input
- **WHEN** capture, parsing or shared safety checks reject it
- **THEN** only a fixed safe reason is returned and no artifact is published.

#### Scenario: Argument errors precede the file workflow
- **GIVEN** invalid count/seed, malformed root or subcommand flags, unknown options
  or excess arguments for this DDL command
- **WHEN** argparse refuses the invocation in human, JSON or debug mode
- **THEN** a fixed DDL argument message and help command contain no raw values,
  paths or inner errors
- **AND** a different selected command retains its previous parser contract.

### Requirement: Review-only no-overwrite CLI

The local CLI SHALL save only one fresh JSON DatasetSpec with counts, fixed
assumptions and review-required status. It SHALL use stable regular-file capture,
refuse links and source aliases, retain one original budget, and publish through
the existing identity-limited atomic artifact writer without overwrite.

#### Scenario: Candidate file
- **GIVEN** supported fictional DDL and a fresh destination
- **WHEN** the command succeeds
- **THEN** the spec loads through the existing DatasetSpec loader
- **AND** separate seeded generation and validation preserve PK/FK and numeric bounds
- **AND** saving the candidate does not approve data or publish a release.

#### Scenario: Existing or unsafe destination
- **GIVEN** an existing destination, alias, symlink, nonregular input or detected mutation
- **WHEN** preflight, capture or publication encounters it
- **THEN** the request fails without replacing user files or publishing a partial spec.
