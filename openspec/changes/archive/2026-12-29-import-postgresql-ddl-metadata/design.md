# Bounded DDL design

A private pure token parser handles only the proposal grammar. Fixed ceilings:
64 KiB input, 8192 tokens, 16 tables, 128 columns total, 63 characters per name,
64 characters per numeric token, depth 4 and 256 comparisons. Inherited byte,
cell, column, character and generation limits can only narrow these ceilings.
Tokens and parser loops check the original GenerationBudget. Comments are
rejected, avoiding unparsed hidden SQL and comment/identifier ambiguities.

The pure mapper emits DatasetSpec 1.1, typed distributions, explicit reviewed
foreign-key relationships and embedded numeric field rules. All fields are
non-nullable. Unknown semantics and synthetic zero null ratios are explicit. Embedded numeric rules retain the selected
synthetic subdomain; native key-type bounds remain independently enforceable.
Plain text receives a bounded synthetic length assumption; temporal defaults
are explicit synthetic 2020-01-01 through 2025-01-01 ranges. Approximate floating
checks remain inclusive. DECIMAL bounds use exact base-ten arithmetic; no FLOAT
conversion. Integer keys use the existing seed/domain identifier stream and
must fit their declared PostgreSQL integer range for the requested seed/count.
Native INTEGER/INT key bounds currently trigger the existing literal privacy veto;
BIGINT and fitting SMALLINT keys retain executable range checks. The veto is not
waived or disguised. Checks on key columns are refused rather than pretending the identifier stream
samples a constrained numeric range.

The private I/O workflow reuses bounded stable regular-file capture and existing
spec artifact publication. It admits a fresh `.json` destination only. It never
opens a database or executes input SQL. The command reports fixed assumptions
and counts; the saved candidate requires separate human review before generation.
Existing DatasetSpec scalar coercion is not PostgreSQL instance validation.

Candidate admission is not a generation guarantee. DECIMAL mapping includes the
fixed `decimal_generation_privacy_may_refuse` assumption, exposed in JSON and a
human CLI warning. Final sampled-value privacy remains mandatory and may refuse
separate generation before bundle publication. A fictional DECIMAL(8,4), seven
rows, seed 0 regression retains that refusal without inferred numeric_measure.
DDL-specific fixed parser errors apply before capture as well as workflow errors;
malformed root/subcommand options cannot echo values. Other selected commands
keep their existing parser behavior, including when a filename equals the DDL
command word. The private fixed-message parser setting is not an approval gate.
