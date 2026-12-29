## ADDED Requirements

### Requirement: Planner Safety Scans Share the Inference Artifact Deadline

The inferred DatasetSpec artifact workflow SHALL pass its active budget into
the planner. The planner SHALL use that budget for its existing profile
safety scan and its existing constructed-specification safety scan when
reviewed overrides or inference options require that scan. These safety
checks SHALL NOT restart the deadline or charge deterministic rule-work units.
The planner's optional keyword-only budget applies to these scans. Calls
omitting it retain their existing safety policy and timing behavior.

#### Scenario: Either nested safety scan exceeds the deadline

- **GIVEN** artifact inference has reached the planner with its original budget
- **WHEN** a classifier in the nested profile or constructed-specification safety scan completes after expiry
- **THEN** the scan refuses the late result before classifying another candidate
- **AND** the error omits candidate values and no artifact is published.

#### Scenario: The caller has sufficient time for the same inference

- **GIVEN** the same safe profile and inference configuration
- **WHEN** the planner finishes its safety scans within the supplied budget
- **THEN** the existing safety decisions and inferred specification bytes are unchanged
- **AND** any earlier rule-work charges are preserved without new charges from these scans.
