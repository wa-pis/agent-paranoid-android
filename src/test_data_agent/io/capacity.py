"""Opt-in, bounded synthetic calibration around the pure capacity forecast."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Literal

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.generation.capacity import CapacityEstimate, estimate_capacity
from test_data_agent.io.capacity_calibration import calibrate_capacity
from test_data_agent.io.capacity_calibration import _calibrate as _calibrate
from test_data_agent.safety import assert_spec_safe


def _budget_findings(spec: DatasetSpec, estimate: CapacityEstimate) -> list[str]:
    from test_data_agent.core.limits import max_generation_count
    policy = spec.generation_settings.execution_policy
    findings = []
    if policy is None:
        if any(e.rows > max_generation_count() for e in estimate.entities):
            findings.append(f"Requested rows exceed the legacy per-table cap {max_generation_count()}; review an explicit execution_policy for supported independent-table streaming.")
    else:
        if sum(e.rows for e in estimate.entities) > policy.max_rows:
            findings.append("Total rows exceed execution_policy.max_rows; reduce counts or review a larger finite policy.")
        if sum(e.cells for e in estimate.entities) > policy.max_cells:
            findings.append("Total cells exceed execution_policy.max_cells; reduce rows/columns or review a larger finite policy.")
        if estimate.file_bytes.high > min(policy.max_output_bytes, policy.max_temporary_bytes):
            findings.append("Forecast high bytes exceed output or temporary-disk policy; calibrate and review disk budgets. Actual byte limits remain authoritative.")
        if policy.engine == 'scalable-relational-v1':
            from test_data_agent.generation.scalable import check_scalable_spec
            try:
                check_scalable_spec(spec)
            except ValueError:
                findings.append('Relational execution is not admitted by this specification and policy; review supported acyclic synthetic keys, rules and finite budgets before generation.')
    return findings



def estimate_dataset_capacity(spec: DatasetSpec, *, database: Literal['logical', 'postgresql'] = 'logical',
                              calibrate: bool = False, sample_rows: int = 2000,
                              workspace: Path | None = None, use_cache: bool = True) -> CapacityEstimate:
    assert_spec_safe(spec)
    if len(spec.entities) > 100 or sum(len(e.fields) for e in spec.entities) > 10_000:
        raise ValueError("capacity estimation exceeds bounded schema size")
    estimate = estimate_capacity(spec, database=database)
    estimate.budget_findings = _budget_findings(spec, estimate)
    if not calibrate:
        return estimate
    return calibrate_capacity(
        spec, estimate=estimate, database=database, sample_rows=sample_rows,
        workspace=workspace, use_cache=use_cache, budget_findings=_budget_findings)


if __name__ == '__main__':
    _calibrate(Path(sys.argv[1]).resolve(), DatasetSpec.model_validate_json(sys.stdin.read()))
