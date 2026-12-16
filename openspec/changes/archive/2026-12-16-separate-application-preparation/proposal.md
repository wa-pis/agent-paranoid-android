# Separate application preparation from execution

## Why

Fetched main `6b20ab6c1efe5fac495e15262673e87275086e1b` combines routing, preflight and execution in the dataset CLI dispatcher; generation parameter normalization shares a function with generation/publication; business-rule binding and GigaChat response handling also mix distinct validation responsibilities. The local shrink patch is retained separately and does not authorize public behavior changes.

## Change

Use small private helpers within current owners: CLI preflight and command families, a typed generation-preparation result, rule-family contract validators, and pure GigaChat response-shape/finish/byte validation. Retain invocation ordering and all public signatures, errors, fixtures, registration, seed behavior and budgets. Add characterization regressions and independent review of the final local snapshot. Strengthen existing architecture guards; reconcile previously delivered OpenSpec independently.

## Safety and scope

No dataset access, external provider calls, dependency changes, new execution engines, approval authority or transformation activation. Publication/rollback and transformation execution remain with their current owners. No automatic dispatch registry, provider framework or wholesale cycle rewrite. The later transformation executor decomposition requires its own scope, characterization evidence and final complete safety review. Local implementation is not remote CI, delivery or release evidence.
