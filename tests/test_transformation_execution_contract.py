"""Finite fictional characterization of executor ordering and restricted results."""

from dataclasses import asdict, replace
from pathlib import Path
from typing import Any
import traceback

import pytest
import yaml

from test_data_agent.core.limits import GenerationBudget
from test_data_agent.core.transformation_approval import ApprovalRequest
from test_data_agent.core.transformation_limits import InputDimension, TransformationLimitError
from test_data_agent.core.transformation_policy import transformation_schema_fingerprint
from test_data_agent.core.transformation_snapshot import SnapshotPart
from test_data_agent.io import transformation_execute as executor
from test_data_agent.io.transformation_source import (
    _profile_transformation_csv, prepare_csv_review_request,
)
from tests.test_transformation_execute import request


class _ObservedBudget(GenerationBudget):
    def __init__(self, *, stop_at: str | None = None) -> None:
        super().__init__(5, clock=lambda: 0.0)
        self.stages: list[str] = []
        self.stop_at = stop_at
        self.failure = TransformationLimitError(InputDimension.OUTPUT_BYTES, 2, 1, "output_run")

    def check(self, stage: str) -> None:
        self.stages.append(stage)
        super().check(stage)
        if stage == self.stop_at:
            raise self.failure


def _execute(material: ApprovalRequest, *, budget: GenerationBudget | None = None,
             max_total_bytes: int = 8192, max_output_bytes: int = 8192) -> executor.CsvTransformationResult:
    return executor.replace_csv_snapshot(material, max_total_bytes=max_total_bytes,
        max_review_bytes=4096, max_output_bytes=max_output_bytes,
        budget=budget if budget is not None else GenerationBudget(5))


def _synthesis_request() -> ApprovalRequest:
    original = request(source_bytes=b"flag,code\ntrue,alpha\nfalse,beta\n")
    policy = yaml.safe_load(next(p.payload for p in original.parts if p.kind == "policy"))
    policy["fields"][1]["behavior"] = {"action": "synthesize", "generation_policy_ref": "gen.yaml"}
    spec = {"schema_version": "1.1", "entities": [{"name": "items", "row_count": 999,
        "fields": [{"name": "code", "data_type": "string"}]}],
        "generation_settings": {"seed": 999}}
    parts = tuple(p for p in original.parts if p.kind == "mapping" and p.name == "all.csv")
    parts += (SnapshotPart("generation_policy", "gen.yaml", yaml.safe_dump(spec).encode()),)
    return prepare_csv_review_request(yaml.safe_dump(policy).encode(),
        next(p for p in original.parts if p.kind == "source"), parts,
        max_total_bytes=8192, max_review_bytes=4096, budget=GenerationBudget(5))


@pytest.mark.parametrize("output_cap", [0, True])
def test_invalid_output_cap_rejects_before_canonicalization(
    monkeypatch: pytest.MonkeyPatch, output_cap: Any,
) -> None:
    material = request()

    def forbidden(*args: Any, **kwargs: Any) -> None:
        pytest.fail("invalid output admission reached canonicalization")

    monkeypatch.setattr(executor, "_canonical_request", forbidden)
    with pytest.raises(executor.TransformationExecutionError) as error:
        _execute(material, max_output_bytes=output_cap)
    assert str(error.value) == "invalid CSV replacement"
    assert error.value.__context__ is None


@pytest.mark.parametrize("kind", ["review", "policy", "evidence", "source", "mapping", "generation_policy"])
def test_each_stale_bound_part_rejects_before_transformation_reader(
    monkeypatch: pytest.MonkeyPatch, kind: str,
) -> None:
    material = _synthesis_request() if kind == "generation_policy" else request()
    stale = replace(material, parts=tuple(
        replace(p, payload=p.payload + b"\n") if p.kind == kind else p for p in material.parts))

    def forbidden(*args: Any, **kwargs: Any) -> None:
        pytest.fail("stale bound material reached transformation rows")

    monkeypatch.setattr(executor, "source_reader", forbidden)
    with pytest.raises(executor.TransformationExecutionError) as error:
        _execute(stale)
    assert str(error.value) == "invalid CSV replacement"
    assert error.value.__context__ is None


@pytest.mark.parametrize("fallback", [False, True])
def test_mapping_compilation_precedes_receipt_refusal_and_reader(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fallback: bool,
) -> None:
    preserve = {"action": "preserve", "authorization_ref": "fictional-only",
                "comment": "Fictional refusal characterization"}
    material = request(behavior={"action": "replace_text", "unmatched": preserve} if fallback else preserve)
    budget = _ObservedBudget()
    events: list[str] = []
    compile_table = executor.compile_text_replacement_table

    def observed_compile(*args: Any, **kwargs: Any) -> Any:
        assert kwargs["budget"] is budget
        events.append("compile")
        return compile_table(*args, **kwargs)

    def refuse_receipt(*args: Any, **kwargs: Any) -> None:
        assert kwargs["budget"] is budget
        events.append("receipt")
        raise ValueError("fictional-private-receipt-marker")

    def forbidden_reader(*args: Any, **kwargs: Any) -> None:
        pytest.fail("receipt refusal reached transformation reader")

    monkeypatch.setattr(executor, "compile_text_replacement_table", observed_compile)
    monkeypatch.setattr(executor, "verify_local_receipt", refuse_receipt)
    monkeypatch.setattr(executor, "source_reader", forbidden_reader)
    with pytest.raises(executor.TransformationExecutionError) as error:
        executor.replace_csv_snapshot(material, max_total_bytes=8192, max_review_bytes=4096,
            max_output_bytes=8192, budget=budget, receipt_path=tmp_path / "absent-receipt")
    assert events == ["compile", "compile", "receipt"]
    assert error.value.__context__ is None
    assert "fictional-private-receipt-marker" not in "".join(traceback.format_exception(error.value))
    assert list(tmp_path.iterdir()) == []


def test_execution_keeps_shared_budget_and_output_row_checkpoint_order(monkeypatch: pytest.MonkeyPatch) -> None:
    material = request()
    budget = _ObservedBudget()
    calls: list[str] = []
    for name in ("_canonical_request", "compile_text_replacement_table", "source_reader"):
        original = getattr(executor, name)

        def observe(*args: Any, _name: str = name, _original: Any = original, **kwargs: Any) -> Any:
            assert kwargs["budget"] is budget
            calls.append(_name)
            return _original(*args, **kwargs)

        monkeypatch.setattr(executor, name, observe)
    _execute(material, budget=budget)
    assert calls == ["_canonical_request", "compile_text_replacement_table",
                     "compile_text_replacement_table", "source_reader"]
    assert [stage for stage in budget.stages if stage in {
        "CSV replacement output", "CSV replacement", "CSV replacement cell",
    }] == [
        "CSV replacement output",  # Header admission.
        "CSV replacement", "CSV replacement cell", "CSV replacement cell", "CSV replacement output",
        "CSV replacement", "CSV replacement cell", "CSV replacement cell", "CSV replacement output",
        "CSV replacement",  # Exhaustion/finalization admission.
    ]


@pytest.mark.parametrize("stage", ["CSV replacement output", "CSV replacement", "CSV replacement cell"])
def test_caller_budget_failure_is_not_reset_or_wrapped(stage: str) -> None:
    budget = _ObservedBudget(stop_at=stage)
    with pytest.raises(TransformationLimitError) as error:
        _execute(request(), budget=budget)
    assert error.value is budget.failure
    assert budget.stages[-1] == stage


def _null_drop_request() -> ApprovalRequest:
    source = SnapshotPart("source", "items", b"code,flag,discard\n\\N,true,alpha\n,false,beta\nalpha,true,gamma\n")
    profile = _profile_transformation_csv(source, null_token="\\N", budget=GenerationBudget(5), max_bytes=8192)
    policy = {"schema_version": "0.1", "seed": 7,
        "schema_fingerprint": transformation_schema_fingerprint(profile),
        "csv_nulls": {"input_token": "\\N", "output_token": "\\N"},
        "file_text_mapping": {"kind": "csv", "path": "flags.csv", "source_columns": ["old"],
                              "replacement_columns": ["new"]},
        "fields": [
            {"entity": "items", "field": "code", "sensitivity": "non_sensitive",
             "behavior": {"action": "substitute", "mapping": {"kind": "inline", "entries": [
                 {"original": [None], "replacement": [""]},
                 {"original": [""], "replacement": [None]},
                 {"original": ["alpha"], "replacement": ["beta"]}]}}},
            {"entity": "items", "field": "flag", "sensitivity": "non_sensitive",
             "behavior": {"action": "replace_text"}},
            {"entity": "items", "field": "discard", "sensitivity": "non_sensitive",
             "behavior": {"action": "drop"}},
        ]}
    return prepare_csv_review_request(yaml.safe_dump(policy).encode(), source,
        (SnapshotPart("mapping", "flags.csv", b"old,new\ntrue,no\nfalse,yes\n"),),
        max_total_bytes=8192, max_review_bytes=4096, budget=GenerationBudget(5))


def test_null_drop_result_has_exact_ordered_bytes_masks_and_origin_counts() -> None:
    result = _execute(_null_drop_request())
    assert result.csv_bytes == b"code,flag\n,no\n\\N,yes\nbeta,no\n"
    assert result.columns == ("code", "flag")
    assert result.rows == (("", "no"), (None, "yes"), ("beta", "no"))
    assert result.mapped_cells == (b"\1\1",) * 3
    assert asdict(result.retention) == {"status": "measured", "scope": "corresponding_output_cells",
        "unchanged_cells": 0, "compared_cells": 6, "excluded_dropped_cells": 3, "unchanged_percent": "0.00"}
    assert result.provenance is not None
    assert asdict(result.provenance) == {"replacement_cells": 6, "synthetic_cells": 0,
        "original_cells": 0, "output_cells": 6, "excluded_dropped_cells": 3,
        "replacement_percent": "100.00", "synthetic_percent": "0.00", "original_percent": "0.00"}
    assert not any(value in repr(result) for value in ("alpha", "beta", "gamma", "\\N"))


def test_complete_bound_totals_and_exact_output_limit_preserve_diagnostics() -> None:
    material = _null_drop_request()
    total = sum(len(part.payload) for part in material.parts)
    payload = b"code,flag\n,no\n\\N,yes\nbeta,no\n"
    assert _execute(material, max_total_bytes=total, max_output_bytes=len(payload)).csv_bytes == payload
    with pytest.raises(TransformationLimitError) as input_error:
        _execute(material, max_total_bytes=total - 1)
    assert input_error.value.dimension is InputDimension.TOTAL_BYTES
    assert input_error.value.origin == "snapshot_run"
    assert input_error.value.amount == total
    with pytest.raises(TransformationLimitError) as output_error:
        _execute(material, max_total_bytes=total, max_output_bytes=len(payload) - 1)
    assert (output_error.value.dimension, output_error.value.origin,
            output_error.value.amount, output_error.value.limit) == (
        InputDimension.OUTPUT_BYTES, "output_run", len(payload), len(payload) - 1)


def test_final_synthesis_rejection_precedes_publication_and_hides_private_context(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    from test_data_agent.io import transformation_publish as publisher

    material = _synthesis_request()
    budget = _ObservedBudget()
    generated = executor.generate_dataset
    seen: list[str] = []

    def observed_generation(spec: Any, seed: int, **kwargs: Any) -> Any:
        assert kwargs["budget"] is budget
        assert seed == 7
        assert spec.entities[0].row_count == 2
        seen.append("generated")
        return generated(spec, seed, **kwargs)

    def final_refusal(rows: Any, spec: Any, **kwargs: Any) -> None:
        assert len(rows["items"]) == 2
        assert budget.stages.count("CSV replacement cell") == 4
        assert budget.stages.count("CSV replacement output") == 3
        seen.append("validated")
        raise ValueError("fictional-private-final-marker")

    def forbidden_publication(*args: Any, **kwargs: Any) -> None:
        pytest.fail("failed final validation reached publication")

    monkeypatch.setattr(executor, "generate_dataset", observed_generation)
    monkeypatch.setattr(executor, "assert_generated_dataset_valid", final_refusal)
    monkeypatch.setattr(publisher, "_publish_test_bundle", forbidden_publication)
    with pytest.raises(publisher.TransformationPublicationError) as error:
        publisher._publish_reviewed_test_snapshot(material, tmp_path / "output", max_total_bytes=8192,
            max_review_bytes=4096, max_output_bytes=8192, budget=budget)
    assert seen == ["generated", "validated"]
    assert error.value.__context__ is None
    assert "fictional-private-final-marker" not in "".join(traceback.format_exception(error.value))
    assert list(tmp_path.iterdir()) == []
