"""Independent arithmetic cases; none are fitted to the relational fixture."""
from __future__ import annotations

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.field import FieldSpec
from test_data_agent.generation.capacity import CapacityEstimate, _identifier_width, estimate_capacity
from test_data_agent.generation.entity_generator import synthetic_identifier


@pytest.mark.parametrize("seed", [0, 7, 42, 2**63 - 1])
@pytest.mark.parametrize("kind", ["integer", "string"])
@pytest.mark.parametrize("pool", [None, 7, 1000])
def test_identifier_width_matches_existing_algorithm_across_seeds_domains_and_pools(
    seed: int, kind: str, pool: int | None,
) -> None:
    field = FieldSpec.model_validate({"name": "key", "data_type": kind, "is_identifier": True,
                                     "distribution": {"kind": "synthetic_identifier", "pool_size": pool}})
    for domain, domains in ((0, 1), (0, 3), (2, 3), (9, 10)):
        for rows in (1, 9, 10, 11, 99, 101):
            actual = sum(len(str(synthetic_identifier("items", field, i, seed, domain=domain,
                                                       domain_count=domains))) for i in range(rows)) / rows
            assert _identifier_width(field, rows, seed, domain, domains) == pytest.approx(actual)


def test_metadata_identifier_width_uses_effective_counts_and_stable_domain_order() -> None:
    data = DatasetSpec.model_validate({
        "entities": [{"name": name, "row_count": 11, "fields": [{"name": "key", "data_type": "integer", "is_identifier": True}]}
                     for name in ("zeta", "alpha")],
        "generation_settings": {"seed": 0, "mode": "load_test", "load_multiplier": 10, "output_format": "csv"},
    })
    before = data.model_dump_json()
    result = estimate_capacity(data)
    for entity, domain in zip(result.entities, (1, 0), strict=True):
        expected = sum(len(str(i * 2 + domain + 1)) for i in range(110))
        assert entity.file_bytes.expected == pytest.approx(6 + expected + 110 * 3)
    assert data.model_dump_json() == before
    assert result.estimator_version == "2"
    assert CapacityEstimate.model_validate(result.model_copy(update={"estimator_version": "1"}).model_dump()).estimator_version == "1"


def test_very_large_count_requires_only_digit_boundaries() -> None:
    field = FieldSpec(name="key", data_type="integer", is_identifier=True)
    # A row loop or allocation would be impossible; bounded integer arithmetic suffices.
    assert 19 < _identifier_width(field, 10**20, 42, 0, 1) < 20
