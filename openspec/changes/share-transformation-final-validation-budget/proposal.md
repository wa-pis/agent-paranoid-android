# Share the invocation budget with final transformation validation

## Why

The locally decomposed executor at SHA-256
`e1e59c1eba43310008fddefed5caaa73eb4b93049956e5b610b5d6f0a79cdcb5`
passes its caller budget through preparation, generation and row execution but
omits it from final `assert_generated_dataset_valid`. The nested validator then
creates a default allowance, losing accumulated rule work and the original
deadline inside this final pass. An outer checkpoint after return cannot enforce
that work allowance or stop a nested loop at the caller's deadline.

## Change

Forward the same explicit invocation budget into final synthesis projection
validation. Keep the existing final checkpoint and outer sanitized failure
boundary. This corrects an implementation gap against ADR-0015 and the existing
shared-budget target; it changes no accepted decision or resource ceiling.
Previously uncharged final work can now exhaust the remaining allowance.

Use fictional offline regressions for cumulative work, controlled deadlines,
shared consumers, safe failure precedence and unchanged ample-budget results.
See [design](design.md) and [tasks](tasks.md). Implementation and verification
are local; remote delivery remains separately open.

## Safety and scope

No signature, supported action, adapter, registration, receipt, source access,
input/output byte cap or publication ownership change. Preserve exact reviewed
snapshot binding, local approval gates, source-free generation separation and
value-free errors. No live database/provider, real input execution, operational
receipt issuance or dataset approval is authorized. This is not a release or
public-activation approval.

## Local candidate verification

The missing keyword is corrected locally. Eighteen frozen fictional regressions
changed from sixteen failures/two passes to eighteen passes. The combined full
project gate passed 6508 tests with 25 skipped and 92.46% coverage on CPython
3.14.2. Independent old/new comparisons found no ample-budget result differences;
controlled final-work/deadline cases verify the intentional accounting change.
See [local verification](local-verification.md). Remote CI and delivery remain
open; no commit, push or release is performed.
