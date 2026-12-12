# Preserve transformation diagnostics with abbreviated runtime flags

## Why

The public parser accepts unambiguous abbreviations of `--json` and `--debug`,
but its early diagnostic routing recognizes only the exact spellings. A root
`--deb` before `transform-execute` therefore selects the ordinary argparse
diagnostic and reflects a rejected argument instead of the existing fixed
transformation error. A root `--js` also sends that failure to human stderr
instead of the requested JSON response. Parser-only fictional inputs reproduce
both effects on fetched main `03763875c7754a0a974dc717f196297da2d58bf8`.

## Change

Make runtime-flag and command classification agree with the accepted parser
syntax. Preserve accepted unambiguous abbreviations while selecting the existing
fixed transformation invalid-arguments diagnostic and requested JSON error
format. Add public-parser regressions that reject fictional arguments before
any handler runs. Keep ordinary command routing, aliases and diagnostic contracts.

The registered command inventory and deferred CLI component ownership remain
unchanged. This is a scoped argument-diagnostic correction, with no cycle
extraction or new transformation capability.

A separate test-only CLI overlay preserves the historical activation patch
bytes. Composition applies the routing correction last and removes it first
on reverse, retaining the complete historical round trip and byte equality
between the composed CLI and current source. This fixture grants no activation.

## Safety and compatibility

Rejected transformation arguments stay out of diagnostics. Tests use fictional
markers and inert parser/dispatch controls, with no source reads, issuer or
execution invocation, receipt creation, database or provider access. This changes no
preservation authority, registration, activation, schema, API signature, public
fixture, dependency pin, resource budget, version or release. Independent review
of the exact complete patch and remote checks remain delivery gates.
