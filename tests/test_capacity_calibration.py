"""Fictional calibration characterization; controlled subprocess observations only."""
from __future__ import annotations

import importlib.metadata
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.io.capacity import estimate_dataset_capacity


def calibration_spec(count: int = 250, *, scalable: bool = True) -> DatasetSpec:
    data = DatasetSpec.model_validate({
        'entities': [{'name': 'gadgets', 'row_count': count, 'primary_key': 'gadget_id',
            'fields': [{'name': 'gadget_id', 'data_type': 'integer', 'is_identifier': True},
                       {'name': 'enabled', 'data_type': 'boolean'}]}],
        'generation_settings': {'seed': 17, 'output_format': 'csv',
            'execution_policy': {'workers': 2, 'max_seconds': 60.}},
    })
    if not scalable:
        data.generation_settings.execution_policy = None
    return data


@pytest.fixture
def measured_child(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    """Keep admission/cache/transport real; supply numeric child measurements."""
    from test_data_agent import trino_work_budget
    observations = SimpleNamespace(processes=[], kills=[], mode='legacy', error=None,
                                   returncode=0, remaining=None)
    monkeypatch.setattr(time, 'time', lambda: 5000.)
    monkeypatch.setattr(time, 'monotonic', lambda: 10.)
    monkeypatch.setattr(os, 'killpg', lambda pid, sig: observations.kills.append((pid, sig)))
    monkeypatch.setattr(trino_work_budget, 'current_query_work_budget',
        lambda: None if observations.remaining is None else SimpleNamespace(
            remaining_invocation_seconds=lambda: observations.remaining))

    class Child:
        pid = 7654321

        def __init__(self, command: list[str], **kwargs: Any) -> None:
            self.command = command
            self.options = {key: value for key, value in kwargs.items() if key != 'env'}
            self.output_limit = kwargs['env']['TEST_DATA_AGENT_MAX_OUTPUT_BYTES']
            self.returncode = observations.returncode
            self.calls: list[tuple[str | None, float | None]] = []
            self.sample: DatasetSpec | None = None
            observations.processes.append(self)

        def communicate(self, payload: str | None = None, *, timeout: float | None = None) -> tuple[str, None]:
            self.calls.append((payload, timeout))
            if payload is None:
                return '', None
            self.sample = DatasetSpec.model_validate_json(payload)
            if observations.error is not None:
                raise observations.error
            entities = {}
            for entity in self.sample.entities:
                measured = {'bytes': entity.row_count*7, 'seconds': 4., 'format_setup_seconds': 1.}
                if observations.mode == 'scalable':
                    measured.update(seconds=10., task_seconds=12., task_count=4,
                                    writing_seconds=4., generation_seconds=8., validation_seconds=4.)
                entities[entity.name] = measured
            return json.dumps({'entities': entities}), None

    monkeypatch.setattr(subprocess, 'Popen', Child)
    return observations


def test_metadata_forecast_never_starts_calibration_or_checks_sample_admission(
    tmp_path: Path, measured_child: SimpleNamespace,
) -> None:
    report = estimate_dataset_capacity(calibration_spec(), sample_rows=-1, workspace=tmp_path)
    assert report.method == 'metadata' and report.duration_seconds is None
    assert measured_child.processes == []
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize('sample_rows', [99, 5001])
def test_calibration_rejects_sample_bounds_before_child_or_cache(
    tmp_path: Path, measured_child: SimpleNamespace, sample_rows: int,
) -> None:
    with pytest.raises(ValueError, match='between 100 and 5000'):
        estimate_dataset_capacity(calibration_spec(), calibrate=True, sample_rows=sample_rows, workspace=tmp_path)
    assert measured_child.processes == []
    assert list(tmp_path.iterdir()) == []


def test_child_receives_private_bounded_copy_and_original_entrypoint(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, measured_child: SimpleNamespace,
) -> None:
    measured_child.remaining = 7.5
    monkeypatch.setenv('TEST_DATA_AGENT_MAX_OUTPUT_BYTES', '1048576')
    data = calibration_spec()
    before = data.model_dump_json()
    report = estimate_dataset_capacity(data, calibrate=True, sample_rows=100, workspace=tmp_path, use_cache=False)
    child, = measured_child.processes
    assert child.command[:3] == [sys.executable, '-m', 'test_data_agent.io.capacity']
    assert Path(child.command[3]).parent == tmp_path
    assert not Path(child.command[3]).exists()
    assert child.options == {'stdin': subprocess.PIPE, 'stdout': subprocess.PIPE,
                            'stderr': subprocess.DEVNULL, 'text': True, 'start_new_session': True}
    assert child.output_limit == '1048576'
    assert child.calls[0][1] == 7.5
    assert child.sample.entities[0].row_count == 100
    policy = child.sample.generation_settings.execution_policy
    assert policy.max_seconds == 25.
    assert policy.max_output_bytes == policy.max_temporary_bytes == 16*1024**2
    assert child.sample.generation_settings.load_multiplier == 1
    assert data.model_dump_json() == before
    assert report.file_bytes.expected == 1750
    assert report.duration_seconds.expected == 8.5
    assert report.duration_stages_seconds['end_to_end'].expected == 8.5
    assert measured_child.kills == [] and list(tmp_path.iterdir()) == []


def test_scalable_extrapolation_retains_task_worker_and_stage_accounting(
    tmp_path: Path, measured_child: SimpleNamespace,
) -> None:
    measured_child.mode = 'scalable'
    report = estimate_dataset_capacity(calibration_spec(), calibrate=True, sample_rows=100,
                                      workspace=tmp_path, use_cache=False)
    assert report.duration_seconds.expected == 25.
    assert {name: value.expected for name, value in report.duration_stages_seconds.items()} == {
        'setup_publication': 0., 'generation': 10., 'validation': 5., 'writing': 10.}
    assert report.calibration['workers'] == 2
    assert list(tmp_path.iterdir()) == []


def test_cache_reuses_only_numeric_measurements_and_known_stage_names(
    tmp_path: Path, measured_child: SimpleNamespace,
) -> None:
    data = calibration_spec()
    original = estimate_dataset_capacity(data, calibrate=True, sample_rows=100, workspace=tmp_path)
    cache = tmp_path/'.apa-capacity-measurement.json'
    payload = json.loads(cache.read_text())
    marker = 'fictional-untrusted-note'
    payload['estimate']['assumptions'] = [marker]
    payload['estimate']['budget_findings'] = [marker]
    payload['estimate']['entities'][0]['entity'] = marker
    payload['estimate']['duration_stages_seconds']['untrusted_stage'] = {'low': 1, 'expected': 2, 'high': 3}
    payload['estimate']['calibration'] = {'note': marker}
    cache.write_text(json.dumps(payload))
    report = estimate_dataset_capacity(data, calibrate=True, sample_rows=100, workspace=tmp_path)
    assert len(measured_child.processes) == 1
    assert report.calibration == {'cache': 'hit', 'sample_rows_per_entity': 100}
    assert report.file_bytes == original.file_bytes and report.duration_seconds == original.duration_seconds
    assert report.entities[0].entity == 'gadgets'
    assert set(report.duration_stages_seconds) == {'end_to_end'}
    assert marker not in report.model_dump_json()
    assert list(tmp_path.iterdir()) == [cache]


@pytest.mark.parametrize('tampering', ['identity', 'malformed', 'foreign-artifact'])
def test_untrusted_or_invalid_cache_is_not_overwritten_after_recalibration(
    tmp_path: Path, measured_child: SimpleNamespace, tampering: str,
) -> None:
    data = calibration_spec()
    estimate_dataset_capacity(data, calibrate=True, sample_rows=100, workspace=tmp_path)
    cache = tmp_path/'.apa-capacity-measurement.json'
    payload = json.loads(cache.read_text())
    if tampering == 'identity':
        payload['estimate']['spec_sha256'] = '0'*64
        original = json.dumps(payload)
    elif tampering == 'foreign-artifact':
        payload['artifact_type'] = 'fictional-unrelated-artifact'
        original = json.dumps(payload)
    else:
        original = '{fictional-malformed'
    cache.write_text(original)
    report = estimate_dataset_capacity(data, calibrate=True, sample_rows=100, workspace=tmp_path)
    assert len(measured_child.processes) == 2
    assert report.calibration.get('cache') != 'hit'
    assert cache.read_text() == original
    assert list(tmp_path.iterdir()) == [cache]


@pytest.mark.parametrize('age', [-1., 3600.])
def test_cache_freshness_requires_nonnegative_age_strictly_below_one_hour(
    tmp_path: Path, measured_child: SimpleNamespace, age: float,
) -> None:
    data = calibration_spec()
    estimate_dataset_capacity(data, calibrate=True, sample_rows=100, workspace=tmp_path)
    cache = tmp_path/'.apa-capacity-measurement.json'
    payload = json.loads(cache.read_text())
    payload['created'] = 5000.-age
    cache.write_text(json.dumps(payload))
    report = estimate_dataset_capacity(data, calibrate=True, sample_rows=100, workspace=tmp_path)
    assert len(measured_child.processes) == 2
    assert report.calibration.get('cache') != 'hit'
    assert json.loads(cache.read_text())['created'] == 5000.


def test_cache_identity_changes_when_database_model_changes(
    tmp_path: Path, measured_child: SimpleNamespace,
) -> None:
    data = calibration_spec()
    estimate_dataset_capacity(data, calibrate=True, sample_rows=100, workspace=tmp_path)
    cache = tmp_path/'.apa-capacity-measurement.json'
    old_key = json.loads(cache.read_text())['key']
    report = estimate_dataset_capacity(data, database='postgresql', calibrate=True, sample_rows=100, workspace=tmp_path)
    assert len(measured_child.processes) == 2
    assert report.postgres_table_bytes is not None
    assert json.loads(cache.read_text())['key'] != old_key


@pytest.mark.parametrize('failure', ['timeout', 'cancel', 'exit'])
def test_child_failure_is_sanitized_reaped_and_private_directory_removed(
    tmp_path: Path, measured_child: SimpleNamespace, failure: str,
) -> None:
    marker = 'fictional-child-detail'
    if failure == 'timeout':
        measured_child.error = subprocess.TimeoutExpired(marker, 30)
    elif failure == 'cancel':
        measured_child.error = KeyboardInterrupt(marker)
    else:
        measured_child.returncode = 9
    with pytest.raises(ValueError, match='bounded synthetic calibration') as caught:
        estimate_dataset_capacity(calibration_spec(), calibrate=True, sample_rows=100,
                                  workspace=tmp_path, use_cache=False)
    assert marker not in str(caught.value)
    child, = measured_child.processes
    assert not Path(child.command[3]).exists()
    if failure != 'exit':
        assert measured_child.kills == [(child.pid, signal.SIGKILL)]
        assert child.calls[-1] == (None, None)
    else:
        assert measured_child.kills == []
    assert list(tmp_path.iterdir()) == []


def test_missing_dependencies_fail_without_child_or_private_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, measured_child: SimpleNamespace,
) -> None:
    def missing(_: str) -> str:
        raise importlib.metadata.PackageNotFoundError('fictional-dependency')
    monkeypatch.setattr(importlib.metadata, 'version', missing)
    with pytest.raises(ValueError, match='installed package and format dependencies') as caught:
        estimate_dataset_capacity(calibration_spec(), calibrate=True, sample_rows=100, workspace=tmp_path)
    assert 'fictional-dependency' not in str(caught.value)
    assert measured_child.processes == [] and list(tmp_path.iterdir()) == []


def test_direct_calibration_uses_original_estimate_and_explicit_findings_callback(
    tmp_path: Path, measured_child: SimpleNamespace,
) -> None:
    from test_data_agent.generation.capacity import CapacityEstimate, estimate_capacity
    from test_data_agent.io.capacity_calibration import calibrate_capacity
    data = calibration_spec()
    before = data.model_dump_json()
    observations = []

    def findings(spec: DatasetSpec, estimate: CapacityEstimate) -> list[str]:
        assert spec is data
        observations.append((estimate, estimate.file_bytes.expected, estimate.method))
        return ['Fictional finite-budget finding.']

    first = estimate_capacity(data)
    result = calibrate_capacity(data, estimate=first, database='logical', sample_rows=100,
                                workspace=tmp_path, use_cache=True, budget_findings=findings)
    assert result is first
    assert observations == [(first, 1750., 'metadata')]
    assert result.budget_findings == ['Fictional finite-budget finding.']
    cached_forecast = estimate_capacity(data)
    cached = calibrate_capacity(data, estimate=cached_forecast, database='logical', sample_rows=100,
                                workspace=tmp_path, use_cache=True, budget_findings=findings)
    assert cached is cached_forecast
    assert observations[-1] == (cached_forecast, 1750., 'synthetic_calibration')
    assert len(observations) == 2 and len(measured_child.processes) == 1
    assert cached.calibration == {'cache': 'hit', 'sample_rows_per_entity': 100}
    assert cached.budget_findings == result.budget_findings
    assert data.model_dump_json() == before


def test_existing_calibration_worker_alias_is_the_same_function() -> None:
    from test_data_agent.io import capacity, capacity_calibration
    assert capacity._calibrate is capacity_calibration._calibrate


def test_changed_estimator_version_invalidates_numeric_cache(
    tmp_path: Path, measured_child: SimpleNamespace,
) -> None:
    from test_data_agent.generation.capacity import estimate_capacity
    from test_data_agent.io.capacity_calibration import calibrate_capacity
    data = calibration_spec()
    previous = estimate_capacity(data).model_copy(update={"estimator_version": "1"})
    calibrate_capacity(data, estimate=previous, database="logical", sample_rows=100,
                       workspace=tmp_path, use_cache=True, budget_findings=lambda *_: [])
    current = estimate_capacity(data)
    calibrated = calibrate_capacity(data, estimate=current, database="logical", sample_rows=100,
                                    workspace=tmp_path, use_cache=True, budget_findings=lambda *_: [])
    assert calibrated.estimator_version == "2"
    assert calibrated.calibration is not None and calibrated.calibration.get("cache") != "hit"
    assert len(measured_child.processes) == 2
