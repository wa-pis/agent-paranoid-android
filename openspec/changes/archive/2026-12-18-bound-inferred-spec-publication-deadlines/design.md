# Shared inference and publication budget

`mcp_generator_server.infer_dataset_spec` captures the current request deadline
through `generation_budget_for_invocation()` before profile loading. Check
before/after loading and after its existing outer `assert_profile_safe` call;
the post-load check also precedes that scan. Pass the original object explicitly
to `io.workflows.infer_dataset_spec_artifact` with `overwrite=False`.

The artifact workflow accepts optional keyword-only `budget` and `overwrite`
(default `True`). An omitted budget creates one bounded invocation budget. Check
entry, after profile safety, after the existing planner and after optional
business-rule validation/attachment. Forward this same object and overwrite
choice to `io.artifacts.write_dataset_spec_artifact`. No phase consumes or resets
deterministic rule-work counters. The root planner and safety helpers keep their
current signatures and inner-loop behavior.

After atomic commit, MCP prepares its metadata-only summary and checks the same
budget immediately before returning success. An expired summary produces the
existing sanitized failure. This later response boundary has no rollback
authority: a specification committed in time remains in place. The existing
atomic commit window alone owns publication rollback; there is no wire-deadline
or hard interruption claim.

The spec writer accepts optional keyword-only `budget` and `overwrite=True`.
Check immediately before/after existing JSON/YAML serialization, then forward
the original budget to `write_bounded_text`, which already supplies deadline
checks to the atomic writer. Temporary flush/fsync and post-publication directory
fsync are followed by its existing checks. Expiry preserves/restores an existing
output or removes a newly published output only while its captured identity
still matches. Concurrent output replacement retains the existing refusal and
identity-limited rollback semantics. The existing atomic compatibility alias
keeps its positional call and delegates to the canonical writer.

Fictional tests use controlled clocks and bounded temporary paths: registered
service plus actual SDK handler, saved/inline profiles, JSON/YAML/YML and source
labels; preexpired/load/safety/planner/rules/serialization/publication expiry;
no-overwrite races and cleanup identity; same-object budget propagation and
unchanged work counters; ample-budget complete bytes/fingerprints and fixed
sanitized errors. Existing contract fixtures are compared without regeneration.
These are local cooperative-boundary tests, not stdio/client acceptance, hard
CPU/RSS preemption, remote database access or a capacity campaign.
