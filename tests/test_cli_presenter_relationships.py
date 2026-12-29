"""Byte-exact relationship presentation contracts for both human agent reports."""
from __future__ import annotations

from pathlib import Path

import pytest

from test_data_agent.agent import AgentPlanSummary, AgentRelationshipSummary, AgentReviewReport
from test_data_agent.cli_presenter import write_agent_plan_review, write_agent_review_report
from test_data_agent.core.relationship import RelationshipType
from test_data_agent.core.settings import OutputFormat


def relationship(
    *, child: str, child_field: str, parent: str, parent_field: str,
    confidence: float, kind: RelationshipType = RelationshipType.MANY_TO_ONE,
) -> AgentRelationshipSummary:
    return AgentRelationshipSummary(
        child_entity=child, child_field=child_field,
        parent_entity=parent, parent_field=parent_field,
        relationship_type=kind, confidence=confidence, status="inferred",
    )


@pytest.mark.parametrize("relationships,section", [
    pytest.param([], "", id="empty"),
    pytest.param([
        relationship(child="orders", child_field="customer_id", parent="customers",
                     parent_field="customer_id", confidence=0.666666),
        relationship(child="order_items", child_field="order_id", parent="orders",
                     parent_field="order_id", confidence=1.0, kind=RelationshipType.ONE_TO_ONE),
        relationship(child="returns", child_field="order_id", parent="orders",
                     parent_field="order_id", confidence=0.0),
    ], "Relationships:\n"
       "  orders.customer_id -> customers.customer_id | many_to_one | confidence: 0.67\n"
       "  order_items.order_id -> orders.order_id | one_to_one | confidence: 1.00\n"
       "  returns.order_id -> orders.order_id | many_to_one | confidence: 0.00\n",
       id="ordered-types-and-rounded-confidence"),
    pytest.param([
        relationship(child="orders\nFORGED", child_field="item\x1b[31m", parent="p" * 81,
                     parent_field="parent\u2028id", confidence=0.125),
    ], "Relationships:\n"
       "  orders\\nFORGED.item\\u001b[31m -> " + "p" * 80 + "..."
       ".parent\\u2028id | many_to_one | confidence: 0.12\n",
       id="escaped-and-bounded-names"),
])
@pytest.mark.parametrize("presenter", ["plan", "report"])
def test_relationship_sections_preserve_complete_stderr_bytes(
    capsys: pytest.CaptureFixture[str], presenter: str,
    relationships: list[AgentRelationshipSummary], section: str,
) -> None:
    workspace = Path("fictional-workspace")
    spec_path = workspace / "dataset_spec.yaml"
    if presenter == "plan":
        summary = AgentPlanSummary(
            source_type="csv", entities=[], relationships=relationships,
            relationship_count=len(relationships), constraint_count=0,
            seed=7, output_format=OutputFormat.CSV,
            assumptions=["fictional assumption"], warnings=["fictional warning"],
        )
        original = summary.model_dump_json()
        write_agent_plan_review(
            heading="Agent plan ready", summary=summary, workspace=workspace,
            spec_path=spec_path, review=None,
        )
        expected = (
            "Agent plan ready: fictional-workspace\n"
            "Source: csv | seed: 7 | format: csv\n"
            "Entities:\n"
            "Sensitive fields: none detected\n"
            + section
            + "Assumption: fictional assumption\n"
            "Warning: fictional warning\n"
            "Review: fictional-workspace/dataset_spec.yaml\n"
            "Approve unavailable: create a new plan with fingerprint-bound approval.\n"
        )
        assert summary.model_dump_json() == original
    else:
        report = AgentReviewReport(
            workspace=workspace, dataset_spec_path=spec_path,
            plan_id="b" * 32, profile_sha256="c" * 64,
            planned_spec_sha256="a" * 64, current_spec_sha256="a" * 64,
            spec_changed_since_plan=False, source_type="csv", seed=7,
            output_format=OutputFormat.CSV, entities=[], relationships=relationships,
            constraint_count=0,
            safety={
                "raw_sensitive_values_blocked": True,
                "unknown_fields_treated_as_sensitive": True,
                "sensitive_field_count": 0, "privacy_rule_count": 0,
            },
            assumptions=["fictional assumption"], warnings=["fictional warning"],
        )
        original = report.model_dump_json()
        write_agent_review_report(report)
        expected = (
            "DatasetSpec review: fictional-workspace\n"
            "Spec: fictional-workspace/dataset_spec.yaml | source: csv | seed: 7 | format: csv\n"
            "Plan ID: " + "b" * 32 + " | changed since plan: no\n"
            "Current spec SHA-256: " + "a" * 64 + "\n"
            "Privacy: raw sensitive values blocked | unknown fields sensitive | "
            "sensitive fields: 0 | privacy rules: 0\n"
            "Entities:\n"
            + section
            + "Constraints: 0\n"
            "Assumption: fictional assumption\n"
            "Warning: fictional warning\n"
            "Approve only after reviewing the complete DatasetSpec:\n"
            "  test-data-agent agent-approve fictional-workspace --reviewed-spec-sha256 "
            + "a" * 64 + "\n"
            "Optional AI advice (review the changed spec again before approval):\n"
            "  test-data-agent agent-advise fictional-workspace --provider openai\n"
        )
        assert report.model_dump_json() == original
    captured = capsys.readouterr()
    assert captured.out.encode() == b""
    assert captured.err.encode() == expected.encode()
