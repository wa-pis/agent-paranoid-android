# Local implementation verification

Base: freshly fetched `origin/main` at
`73f3d88e5a3f405f4ddbb89838a76d8569c70434`; clean isolated worktree
`codex/prepare-1-9-ddl`. Python 3.13.14, existing locked development environment;
no dependency or version change. Only fictional bounded temporary outputs.

Implemented the stated strict subset, pure dataclass boundaries and existing
DatasetSpec/rule/safety mapping, local single-capture file workflow and
`import-postgres-ddl`. No SQL engine, database/provider access, source rows,
MCP registration, package-root Python API or transformation activation was added.
The 32-command parser fixture adds only the new command. The new additive
activation overlay preserves the historical patch bytes and full reversibility.

Local evidence:

- 152 new DDL tests passed: native scalar generation, exact DECIMAL, acyclic
  integer PK/FK, forward references, seeded repeat equality, saved CSV reload,
  tampered PK/FK/numeric rejection, strict unsupported/malformed input and
  sensitive-name/literal vetoes, all fixed/inherited limits, original deadline
  stages, no file/SQL/provider/generation calls in mapping, source mutation,
  nonregular/linked inputs, no-overwrite and competing publication, safe
  human/JSON/debug failure conversion with detached exception contexts.
- Final combined DDL/contract/parser/architecture/documentation/activation and
  existing JSON-import regression run: **718 passed**. This includes all 152 new
  DDL cases and preserves the complete historical patch composition, previous
  importer and its safety. Earlier overlapping focused runs are not summed.
- Whole-source mypy (186 files), Ruff over src/tests/scripts, strict MkDocs and
  all 35 active/baseline OpenSpec validations passed.

Shared literal privacy currently vetoes native INTEGER/INT key range endpoints;
this is explicitly documented and tested as a safe refusal. BIGINT and fitting
SMALLINT keys work, and ordinary INTEGER fields use declared narrowed synthetic
ranges. No numeric_measure is invented and no literal is disguised to bypass
policy. Standalone UNIQUE, composite/nullable/cyclic relationships and unsupported
SQL semantics remain explicit refusals.

The full release gate, independent review of the final exact implementation SHA,
remote CI, canonical-baseline reconciliation and release acceptance are separate
outstanding delivery evidence. This note does not assert an external pilot,
human audit, release or authorization of a dataset.

## Independent-review corrections

The first exact-SHA review found two P2 gaps rather than approving the initial
candidate: final sampled DECIMAL privacy was not explicit in import assumptions,
and argparse could echo untrusted invalid option values before the safe workflow.
The correction does not change final-value policy or infer numeric_measure.
DECIMAL candidates now expose a fixed warning/assumption, and fictional
DECIMAL(8,4), seven rows, seed 0 demonstrates safe refusal before bundle
publication. DDL-specific parser errors now use a fixed message for malformed
count/seed, unknown/excess arguments and root/subcommand runtime flags. Other
selected commands retain previous parsing behavior.

The corrected DDL/contract/parser/architecture/documentation/activation and
JSON-import suite passed **770 tests** before the final bilingual warning/example
parity case was added. The new DDL suite includes 53 corrective regressions. Whole-source mypy (186 files) and Ruff passed. Exact corrected-SHA
review and full combined compatibility gates apply to the correction, not the
reviewer's rejected initial candidate.

The first compatibility run named a nonexistent transformation test file, so no
tests ran; the corrected combined invocation above passed. A separate existing
transformation CLI run passed 32 cases and failed its fictional controlling-TTY
case under sandbox restrictions; the permitted PTY-enabled retry passed all
33 cases. These setup/environment failures are not counted as passed checks.
