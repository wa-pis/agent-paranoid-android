# Change Proposal: deep-refactor-original-targets

## Summary

Resume the original production-code refactoring program authorized by the owner
on 2026-12-30. Consolidate repeated policy and configuration logic in independently
reviewed increments while retaining public behavior, safety and deterministic
outputs. The limited 1.9.0rc1 technical GO does not complete this program.

## Motivation

The qualified main `21e4b9c80f3ee7c5a439bc27222326569c457879` has 42494
production physical lines and total Radon function complexity 10158. The original
baseline is 42473 lines and complexity 10165. The original reduction goals remain
unmet; moving branches into new functions alone cannot demonstrate progress.

## Scope

- Retain the original census method, baseline and explicit completion gates.
- Consolidate proven repeated configuration/policy behavior below adapters.
- Reduce F/E complexity through coherent ownership and shared semantics.
- Preserve direct-service and CLI/Python/MCP compatibility with focused and full
  regression evidence, independent exact-SHA review and applicable CI.
- Continue hourly coordinated work and once-daily reporting until the original
  goals are met; do not stop on a partial increment's technical PASS.

Out of scope: new source access, changed generation semantics, public API removal,
dependency upgrades, changed activation, automatic main merges, publication,
rewriting historical evidence or declaring external human work complete.

## Safety Impact

No new SQL, data access, disclosure or preservation authority is introduced.
Common configuration policy must preserve adapter-specific error types/messages,
credential resolution order, allowlists, finite budgets and explicit opt-ins.
Tests use fictional local inputs only. Error paths must remain value-free.

## Compatibility

Public CLI, Python and MCP contracts, schemas, artifact names, deterministic
outputs and resource limits remain unchanged. Existing helper compatibility
surfaces are retained where callers use them. New internal helpers do not grant
authority or bypass source-specific validation.

See [the program ledger](../../../docs/development/deep-refactor-original-targets.md)
for the baseline, thresholds, current gaps and per-increment evidence.
