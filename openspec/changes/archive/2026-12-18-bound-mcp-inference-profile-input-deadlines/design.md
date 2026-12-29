# Share the captured inference budget with ingress safety

MCP `infer_dataset_spec` supplies the original invocation budget to the inline
loader's safety scan and the shared post-load `assert_profile_safe` scan. The
helper already checks at field and candidate boundaries and after classification;
no budget is recaptured or work counters charged. The inline advisory caller
still omits this optional internal budget. Calling the MCP inference handler
without a request context uses the existing finite fallback at these scans.
Profile parse and normalization,
including the legacy JSON adapter, keep their existing behavior. An in-progress
classifier call runs to completion; this is cooperative deadline handling.

Expiry stops at the next checkpoint, before another candidate or the artifact
workflow. Existing value-free diagnostics, workspace confinement, no-overwrite
behavior and sufficient-budget output bytes remain unchanged.
