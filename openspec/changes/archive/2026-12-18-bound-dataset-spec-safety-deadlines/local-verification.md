# Local verification

This records the original local candidate before the correction that reuses
the policy budget between early scalable admission and writer admission.
The results below do not cover that handoff.

Source: fetched `origin/main` `82c9c4798573934a5b3293aa7acf060828da2b44`
(tree `3fc493ddbe83f6e4895e63609a4f3e4775f3881b`). No package or lock was
changed. The frozen test environment used Python 3.14.2 and MCP 2.2.0.

`tests/test_spec_safety_deadlines.py` contains 25 finite fictional controlled
clock cases. The initial 24 failed before runtime changes. Independent review
then reproduced another delayed scan through actual FastMCP scalable admission;
that regression failed before the I/O workflow bound its policy budget to the
original request. All 25 now pass. The final focused run passed 606 tests
including generation, reports, privacy and normalization deadlines, PostgreSQL
rendering, scalable and streaming routes, architecture, inference publication,
documentation and historical activation composition. Ruff and mypy passed.

Independent fictional comparisons on the exact source tree and candidate
observed zero additional detector calls after expiry across 13 cases versus 99
on the source. They retained equal rule-work counters, and exact seeded CSV,
report JSON and SQL bytes in 12 sufficiently budgeted cases. Nine privacy
decisions matched. A second independent review compared 55 spec safety cases
and ten DECIMAL inputs, including rejection messages, and verified the corrected
SDK case. No actionable issue remained.

These checks cover the cooperative spec scan, not hard interruption or behavior
inside profile/planner loops. The separate remote-CI and reviewed merged
delivery task remains open.
