# Design

Follow ADR-0003, ADR-0007, ADR-0012, ADR-0013 and ADR-0014. These remain accepted decisions; no successor decision is proposed.

- CLI dispatch keeps live symbol resolution, optional imports, injected callbacks and `None` for unhandled commands. Shared path/rule preflight runs before any dispatch as before. Parser and activation overlays remain intact.
- Generation preparation deep-copies caller spec and derives the same effective count, mode, seed, format and eligibility flags in the original order. It performs no filesystem publication, generation or budget allocation. Admission, business embedding, engine invocation, shared budget and identity-limited cleanup retain their current owners/order.
- Rule-family validators are private; empty-rule rejection, conditional-writer checks, total-work preflight and field/row/cross-table/scenario order remain explicit at the orchestrator.
- GigaChat normalization checks message cardinality before finish reason and body shape, then UTF-8 bytes before proposal parsing. It returns typed content or fixed value-free failure information. SDK lifecycle, retries, clock, bounded diagnostics and local restoration stay in the adapter.

Use only bounded fictional inputs and offline fake providers. Golden public contracts and source-bound historical evidence must not be rewritten to mask a regression. No quantified performance gain or LOC target is promised. Each slice must justify its added indirection by an independent responsibility and direct invariant coverage.
