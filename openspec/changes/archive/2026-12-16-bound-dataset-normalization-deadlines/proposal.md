# Bound dataset normalization by the invocation deadline

## Why

After the locally reviewed schema/privacy follow-ups, finite fictional probes
on freshly fetched `origin/main` `31ed9b3595c7da1f8255b05acfc225af82bbdc38`
with the preserved local privacy correction found that normalization still lacks
its caller deadline. Across 27 report/combined-validation/SQL runs, a parser
expired a controlled one-second budget; a twelve-cell pass still performed
eleven more parses and returned its converted view before the outer deadline
check rejected. A separate final-cell probe performed `row.copy()` after parser
expiry. No successful public result or publication was demonstrated. Direct
`generate_dataset` and transformation synthesis do not call this helper.

## What changes

Add an optional keyword-only `GenerationBudget` to the internal normalizer,
forward exactly the original budget at its two reconciliation callers, and
check entry/completion, schema field preparation, entity/row/cell traversal and
post-parser allocation boundaries. Cover empty, malformed and continuation
paths. Use fixed value-free stage text and no rule-work consumption/reset.
Preserve ample-budget normalization, ordered errors, copy-on-write identity,
caller objects, DECIMAL/text content and deterministic output. Internal calls
that omit a budget get one bounded default.

## Scope and limits

This bounds cooperative normalization only, not a single parser/copy operation
or spec/profile scans. No source reads, SQL permissions, approval/receipt,
activation, registration, resource ceiling, dependency/version or release
changes. Existing public exception/sanitization/publication boundaries stay in
place. Keep the prior 37-path candidate snapshot and historical verification
records intact; new shared-document additions have separate evidence. Freeze
red tests before runtime edits, pass full local checks and independent review.
Commit/push/remote CI/reviewed delivery and later archival remain separate.
