"""Deterministic synthetic entity generation."""

from __future__ import annotations

import random
import string
import math
from datetime import datetime, timedelta
from typing import Any, Literal, TYPE_CHECKING

if TYPE_CHECKING:
    from test_data_agent.rules.validation import BusinessValidationReport

from faker import Faker

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.decimal_units import sample_decimal, decimal_from_units, decimal_to_units
from test_data_agent.core.distribution import (
    BooleanDistribution,
    CategoricalDistribution,
    DateRangeDistribution,
    DateTimeRangeDistribution,
    FieldDistribution,
    DecimalRangeDistribution,
    NumericDistribution,
    NumericShapeDistribution,
    StringPatternDistribution,
    SyntheticIdentifierDistribution,
)
from test_data_agent.core.entity import EntitySpec
from test_data_agent.core.field import FieldSpec, FieldType
from test_data_agent.core.limits import (
    GenerationBudget, GenerationLimitError, enforce_output_payload_size,
    enforce_row_count_limit, max_input_cell_chars,
)
from test_data_agent.core.privacy import (
    SYNTHETIC_PREFIX,
    is_sensitive_field,
)
from test_data_agent.core.settings import GenerationMode, MIN_GENERATION_SEED, MAX_GENERATION_SEED
from test_data_agent.generation.constraint_solver import solve_constraints
from test_data_agent.generation.limits import estimate_dataset_output_bytes, enforce_dataset_rule_work
from test_data_agent.generation.semantic_provider import (
    SemanticValueProvider,
    SemanticValueRequest,
    request_semantic_value,
)
from test_data_agent.safety import assert_spec_safe
from test_data_agent.validation.reconciliation import assert_generated_dataset_valid


def generate_dataset(
    spec: DatasetSpec,
    seed: int,
    *,
    budget: GenerationBudget | None = None,
    semantic_provider: SemanticValueProvider | None = None,
    business_reports: list[BusinessValidationReport] | None = None,
) -> dict[str, list[dict[str, Any]]]:
    if type(seed) is not int or not MIN_GENERATION_SEED <= seed <= MAX_GENERATION_SEED:
        raise GenerationLimitError("seed must be a signed 64-bit integer")
    budget = budget or GenerationBudget()
    validation_spec = spec.model_copy(deep=True)
    rows_by_entity = _generate_dataset_candidates(
        validation_spec, seed, budget=budget, semantic_provider=semantic_provider,
        business_reports=business_reports,
    )
    if validation_spec.generation_settings.mode == GenerationMode.LOAD_TEST:
        for entity in validation_spec.entities:
            entity.row_count *= validation_spec.generation_settings.load_multiplier
    assert_generated_dataset_valid(rows_by_entity, validation_spec, budget=budget)
    return rows_by_entity


def _generate_dataset_candidates(
    spec: DatasetSpec,
    seed: int,
    *,
    budget: GenerationBudget | None = None,
    semantic_provider: SemanticValueProvider | None = None,
    business_reports: list[BusinessValidationReport] | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Private candidates: consumers validate before callbacks or external I/O."""
    if type(seed) is not int or not MIN_GENERATION_SEED <= seed <= MAX_GENERATION_SEED:
        raise GenerationLimitError("seed must be a signed 64-bit integer")
    if spec.generation_settings.execution_policy is not None:
        raise ValueError("scalable-v1 streams to files; use generate_dataset_bundle instead of in-memory generate_dataset")
    budget = budget or GenerationBudget()
    assert_spec_safe(spec, budget=budget)
    spec = spec.model_copy(deep=True)
    if spec.generation_settings.mode == GenerationMode.LOAD_TEST:
        for entity in spec.entities:
            entity.row_count *= spec.generation_settings.load_multiplier
    budget.check("generation allocation preflight")
    enforce_output_payload_size(estimate_dataset_output_bytes(spec), label="estimated generated data")
    budget.check("generation allocation preflight")
    enforce_dataset_rule_work(spec, budget=budget)
    if spec.business_rules is not None:
        from test_data_agent.rules.contract import validate_business_rules_for_spec
        validate_business_rules_for_spec(spec.business_rules, spec)
    if spec.relational_scenarios:
        from test_data_agent.rules.relational_scenarios import prepare_relational_scenarios
        prepare_relational_scenarios(spec, tuple(spec.relational_scenarios), seed=seed, budget=budget)
    rows_by_entity: dict[str, list[dict[str, Any]]] = {}
    faker = create_faker(spec.generation_settings.locale)
    faker.seed_instance(seed)
    mode = spec.generation_settings.mode
    invalid_ratio = spec.generation_settings.invalid_ratio
    identifier_domains = {
        key: index for index, key in enumerate(sorted(
            (entity.name, field.name)
            for entity in spec.entities for field in entity.fields
            if field.is_identifier
        ))
    }
    for entity_index, entity in enumerate(spec.entities):
        budget.check(f"entity {entity.name!r} setup")
        enforce_row_count_limit(entity.row_count)
        rng = random.Random(seed + entity_index)
        rows: list[dict[str, Any]] = []
        distributions = [field.typed_distribution for field in entity.fields]
        for row_index in range(entity.row_count):
            budget.check(f"entity {entity.name!r} row generation")
            rows.append(
                generate_row(
                    entity,
                    row_index,
                    rng,
                    faker,
                    seed,
                    # Rule-controlled negative cases require a valid formula baseline.
                    mode=GenerationMode.VALID if spec.relational_scenarios or spec.business_rules is not None and mode in {GenerationMode.NEGATIVE, GenerationMode.MIXED} else mode,
                    invalid_ratio=invalid_ratio,
                    semantic_provider=semantic_provider,
                    identifier_domains=identifier_domains,
                    distributions=distributions,
                )
            )
        rows_by_entity[entity.name] = rows
    budget.check("constraint solving")
    solve_constraints(rows_by_entity, spec, seed=seed, budget=budget)
    budget.check("constraint solving")
    if spec.business_rules is not None:
        from test_data_agent.rules.business_config import apply_and_validate_business_rules
        from test_data_agent.generation.constraint_solver import default_value_for_field
        report = apply_and_validate_business_rules(
            rows_by_entity, spec.business_rules, seed=seed, mode=mode,
            invalid_ratio=spec.generation_settings.invalid_ratio, spec=spec, budget=budget,
            field_defaults={entity.name: {field.name: default_value_for_field(field) for field in entity.fields} for entity in spec.entities},
        )
        if business_reports is not None:
            business_reports.append(report)
        if not report.valid and mode not in {GenerationMode.MIXED, GenerationMode.NEGATIVE}:
            raise ValueError("generated dataset failed business-rule validation")
        if mode in {GenerationMode.MIXED, GenerationMode.NEGATIVE} and not report.expectations_met:
            raise ValueError("generated dataset has unexpected business-rule violations")
    return rows_by_entity


def create_faker(locale: str | None) -> Faker:
    try:
        return Faker(locale) if locale is not None else Faker()
    except AttributeError as exc:
        raise ValueError(f"unsupported generation locale: {locale!r}") from exc


def generate_row(
    entity: EntitySpec,
    row_index: int,
    rng: random.Random,
    faker: Faker,
    seed: int,
    *,
    mode: GenerationMode,
    invalid_ratio: float,
    semantic_provider: SemanticValueProvider | None = None,
    identifier_domains: dict[tuple[str, str], int] | None = None,
    distributions: list[FieldDistribution | None] | None = None,
) -> dict[str, Any]:
    if distributions is None:
        distributions = [field.typed_distribution for field in entity.fields]
    return {
        field.name: generate_field_value(
            entity.name,
            field,
            row_index,
            rng,
            faker,
            seed,
            mode=mode,
            resolved_distribution=distribution,
            invalid_ratio=invalid_ratio,
            semantic_provider=semantic_provider,
            allow_null=field.name != entity.primary_key,
            identifier_domain=(identifier_domains or {}).get((entity.name, field.name), 0),
            identifier_domain_count=max(1, len(identifier_domains or {})),
        )
        for field, distribution in zip(entity.fields, distributions, strict=True)
    }


def generate_field_value(
    entity_name: str,
    field: FieldSpec,
    row_index: int,
    rng: random.Random,
    faker: Faker,
    seed: int,
    *,
    mode: GenerationMode,
    invalid_ratio: float,
    semantic_provider: SemanticValueProvider | None = None,
    allow_null: bool = True,
    identifier_domain: int = 0,
    identifier_domain_count: int = 1,
    resolved_distribution: FieldDistribution | None | Literal[False] = False,
) -> Any:
    if allow_null and field.nullable:
        if mode == GenerationMode.EDGE:
            if field.null_ratio > 0 and row_index % 4 == 3:
                return None
        elif rng.random() < field.null_ratio:
            return None
    if should_generate_invalid_value(field, rng, mode=mode, invalid_ratio=invalid_ratio):
        return invalid_value_for_type(field.data_type)
    if field.is_identifier:
        return synthetic_identifier(
            entity_name, field, row_index, seed,
            domain=identifier_domain, domain_count=identifier_domain_count,
        )
    if field.sensitive and field.data_type == FieldType.STRING:
        return synthetic_sensitive_value(field, faker)
    if mode == GenerationMode.EDGE:
        return edge_field_value(field, row_index, rng)
    if (
        semantic_provider is not None
        and field.data_type != FieldType.DECIMAL
        and field.semantic_type is not None
        and not is_sensitive_field(field.name, field.semantic_type)
    ):
        provider_value = request_semantic_value(
            semantic_provider,
            SemanticValueRequest(
                entity_name=entity_name,
                field_name=field.name,
                semantic_type=field.semantic_type,
                data_type=field.data_type,
                row_index=row_index,
                seed=seed,
            ),
        )
        if provider_value is not None:
            return provider_value
    distribution = field.distribution or {}
    typed_distribution = field.typed_distribution if resolved_distribution is False else resolved_distribution
    if isinstance(typed_distribution, CategoricalDistribution) and typed_distribution.categories:
        return weighted_choice(typed_distribution.categories, rng)
    if field.data_type == FieldType.INTEGER:
        numeric_distribution = typed_distribution if isinstance(typed_distribution, NumericDistribution) else None
        numeric_shape = typed_distribution if isinstance(typed_distribution, NumericShapeDistribution) else None
        return int(round(ranged_number(numeric_distribution, numeric_shape, distribution, rng, default_min=0, default_max=1000)))
    if field.data_type == FieldType.FLOAT:
        numeric_distribution = typed_distribution if isinstance(typed_distribution, NumericDistribution) else None
        numeric_shape = typed_distribution if isinstance(typed_distribution, NumericShapeDistribution) else None
        value = ranged_number(numeric_distribution, numeric_shape, distribution, rng, default_min=0.0, default_max=1000.0)
        return value if numeric_shape is not None and numeric_shape.subunit_ratio else round(value, 6)
    if field.data_type == FieldType.DECIMAL:
        assert isinstance(typed_distribution, DecimalRangeDistribution)
        return sample_decimal(
            rng, low=typed_distribution.min, high=typed_distribution.max,
            precision=typed_distribution.precision, scale=typed_distribution.scale,
        )
    if field.data_type == FieldType.BOOLEAN:
        return boolean_value(
            typed_distribution if isinstance(typed_distribution, BooleanDistribution) else None,
            distribution, rng,
        )
    if field.data_type == FieldType.DATE:
        return ranged_datetime(
            typed_distribution if isinstance(typed_distribution, DateRangeDistribution) else None,
            distribution, rng, date_only=True,
        )
    if field.data_type == FieldType.DATETIME:
        return ranged_datetime(
            typed_distribution if isinstance(typed_distribution, DateTimeRangeDistribution) else None,
            distribution, rng, date_only=False,
        )
    return synthetic_string(
        field, typed_distribution if isinstance(typed_distribution, StringPatternDistribution) else None, rng,
    )


def edge_field_value(field: FieldSpec, row_index: int, rng: random.Random) -> Any:
    """Cycle valid boundaries; constraint solving retains relational invariants."""
    distribution = field.typed_distribution
    if isinstance(distribution, CategoricalDistribution) and distribution.categories:
        return distribution.categories[row_index % len(distribution.categories)].value
    if field.data_type in {FieldType.INTEGER, FieldType.FLOAT}:
        low: int | float = 0
        high: int | float = 1000
        if isinstance(distribution, NumericDistribution):
            low = distribution.min_value if distribution.min_value is not None else low
            high = distribution.max_value if distribution.max_value is not None else high
            low *= distribution.scale_factor
            high *= distribution.scale_factor
        elif isinstance(distribution, NumericShapeDistribution):
            bound = 9.0 * 10.0 ** distribution.max_abs_magnitude
            low = -bound if distribution.has_negative else 0
            high = bound if distribution.has_positive else 0
        if field.data_type == FieldType.INTEGER:
            low, high = math.ceil(low), math.floor(high)
            if low > high:
                raise ValueError("integer range contains no valid integer")
        values = [low, high]
        if low <= 0 <= high:
            values.append(0)
        return values[row_index % len(values)]
    if isinstance(distribution, DecimalRangeDistribution):
        low_units = decimal_to_units(distribution.min, precision=distribution.precision, scale=distribution.scale)
        high_units = decimal_to_units(distribution.max, precision=distribution.precision, scale=distribution.scale)
        units = [low_units, high_units]
        if low_units <= 0 <= high_units:
            units.append(0)
        return decimal_from_units(units[row_index % len(units)], precision=distribution.precision, scale=distribution.scale)
    if field.data_type == FieldType.BOOLEAN:
        if isinstance(distribution, BooleanDistribution) and distribution.true_ratio in (0, 1):
            return bool(distribution.true_ratio)
        return bool(row_index % 2)
    if field.data_type in {FieldType.DATE, FieldType.DATETIME}:
        bounds = distribution if isinstance(distribution, (DateRangeDistribution, DateTimeRangeDistribution)) else None
        low_date = (bounds.min if bounds is not None else None) or "2020-01-01"
        high_date = (bounds.max if bounds is not None else None) or "2025-01-01"
        selected = low_date if row_index % 2 == 0 else high_date
        fixed = {"min": selected, "max": selected}
        return ranged_datetime(None, fixed, rng, date_only=field.data_type == FieldType.DATE)
    pattern = distribution if isinstance(distribution, StringPatternDistribution) else None
    low_length = pattern.min_length if pattern is not None else 6
    high_length = pattern.max_length if pattern is not None else 12
    length = low_length if row_index % 2 == 0 else high_length
    if length == 0:
        if field.nullable:
            return ""
        if high_length == 0:
            raise ValueError("required string field cannot have zero maximum length")
    fixed_pattern = StringPatternDistribution(min_length=max(1, length), max_length=max(1, length))
    return synthetic_string(field, fixed_pattern, rng)


def synthetic_identifier(
    entity_name: str, field: FieldSpec, row_index: int, seed: int,
    *, domain: int = 0, domain_count: int = 1,
) -> Any:
    # Disjoint residue classes avoid hash collisions and fixed-size row blocks.
    distribution = field.typed_distribution
    if isinstance(distribution, SyntheticIdentifierDistribution) and distribution.pool_size is not None:
        row_index %= distribution.pool_size
    value = (seed * 1_000_000 + row_index) * domain_count + domain + 1
    if field.data_type == FieldType.INTEGER:
        return value
    return f"{SYNTHETIC_PREFIX}{value}"


def synthetic_sensitive_value(field: FieldSpec, faker: Faker) -> str:
    if field.semantic_type == "email":
        return f"{faker.user_name()}@example.test"
    if field.semantic_type == "phone":
        return f"+1-202-555-{faker.random_int(min=100, max=199):04d}"
    if field.semantic_type == "ssn":
        return f"000-00-{faker.random_int(min=0, max=9999):04d}"
    return f"{SYNTHETIC_PREFIX}{faker.uuid4()[:12]}"


def weighted_choice(categories: list[Any], rng: random.Random) -> Any:
    def category_count(item: Any) -> float:
        if hasattr(item, "count"):
            return float(item.count)
        return float(item.get("count", 1))

    def category_value(item: Any) -> Any:
        if hasattr(item, "value"):
            return item.value
        return item.get("value")

    total = sum(category_count(item) for item in categories)
    pick = rng.uniform(0, total)
    cursor = 0.0
    for item in categories:
        cursor += category_count(item)
        if pick <= cursor:
            return category_value(item)
    return category_value(categories[-1])


def ranged_number(
    typed_distribution: NumericDistribution | None,
    numeric_shape: NumericShapeDistribution | None,
    distribution: dict[str, Any],
    rng: random.Random,
    default_min: float,
    default_max: float,
) -> float:
    if typed_distribution is not None:
        low = typed_distribution.p05 if typed_distribution.p05 is not None else typed_distribution.min_value
        high = typed_distribution.p95 if typed_distribution.p95 is not None else typed_distribution.max_value
        scale_factor = typed_distribution.scale_factor
    elif numeric_shape is not None:
        if numeric_shape.zero_ratio is not None or numeric_shape.subunit_ratio is not None:
            pick = rng.random()
            if pick < (numeric_shape.zero_ratio or 0):
                return 0.0
            if pick < (numeric_shape.zero_ratio or 0) + (numeric_shape.subunit_ratio or 0):
                lower = 10.0 ** (numeric_shape.min_subunit_magnitude or -1)
                upper = min(0.999999, 9.0 * 10.0 ** numeric_shape.max_abs_magnitude)
                value = rng.uniform(lower, max(lower, upper))
                return -value if numeric_shape.has_negative and (not numeric_shape.has_positive or rng.random() < 0.5) else value
        bound = 9.0 * (10.0**numeric_shape.max_abs_magnitude)
        low = -bound if numeric_shape.has_negative else 0.0
        high = bound if numeric_shape.has_positive else 0.0
        scale_factor = 1.0
    else:
        low = distribution.get("p05", distribution.get("min_value", default_min))
        high = distribution.get("p95", distribution.get("max_value", default_max))
        scale_factor = 1.0
    low = default_min if low is None else low
    high = default_max if high is None else high
    low = float(low) * scale_factor
    high = float(high) * scale_factor
    if low == high:
        return low
    return rng.uniform(low, high)


def boolean_value(
    typed_distribution: BooleanDistribution | None,
    distribution: dict[str, Any],
    rng: random.Random,
) -> bool:
    true_ratio = typed_distribution.true_ratio if typed_distribution is not None else float(distribution.get("true_ratio", 0.5))
    return rng.random() < float(true_ratio)


def ranged_datetime(
    typed_distribution: DateRangeDistribution | DateTimeRangeDistribution | None,
    distribution: dict[str, Any],
    rng: random.Random,
    date_only: bool,
) -> str:
    if typed_distribution is not None:
        low = parse_datetime(typed_distribution.min) or datetime(2020, 1, 1)
        high = parse_datetime(typed_distribution.max) or datetime(2025, 1, 1)
    else:
        low = parse_datetime(distribution.get("min")) or datetime(2020, 1, 1)
        high = parse_datetime(distribution.get("max")) or datetime(2025, 1, 1)
    if low.tzinfo is not None and high.tzinfo is None:
        high = high.replace(tzinfo=low.tzinfo)
    elif high.tzinfo is not None and low.tzinfo is None:
        low = low.replace(tzinfo=high.tzinfo)
    if low > high:
        raise ValueError("date/time range effective minimum exceeds maximum; supply ordered explicit bounds")
    interval = high - low
    seconds = interval.days * 86_400 + interval.seconds
    value = low + timedelta(seconds=rng.randint(0, seconds))
    return value.date().isoformat() if date_only else value.isoformat()


def parse_datetime(value: Any) -> datetime | None:
    if value is None:
        return None
    try:
        text = str(value)
        if "T" not in text and " " not in text:
            return datetime.fromisoformat(text + "T00:00:00")
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None


def synthetic_string(field: FieldSpec, typed_distribution: StringPatternDistribution | None, rng: random.Random) -> str:
    distribution = field.distribution or {}
    if typed_distribution is not None:
        min_length = typed_distribution.min_length
        max_length = typed_distribution.max_length
    else:
        min_length = int(distribution.get("min_length", 6))
        max_length = int(distribution.get("max_length", max(min_length, 12)))
    if max_length > max_input_cell_chars():
        raise GenerationLimitError("generated string exceeds configured cell size limit")
    if max_length == 0:
        if field.nullable:
            return ""
        raise ValueError("required string field cannot have zero maximum length")
    length = rng.randint(max(1, min_length), max_length)
    # Keep at least six random characters when the requested length permits.
    prefix = SYNTHETIC_PREFIX if length >= len(SYNTHETIC_PREFIX) + 6 else ("syn_" if length >= 10 else "")
    return prefix + "".join(rng.choice(string.ascii_lowercase) for _ in range(length - len(prefix)))


def should_generate_invalid_value(
    field: FieldSpec,
    rng: random.Random,
    *,
    mode: GenerationMode,
    invalid_ratio: float,
) -> bool:
    if field.is_identifier:
        return False
    if mode == GenerationMode.NEGATIVE:
        return True
    if mode != GenerationMode.MIXED:
        return False
    return invalid_ratio > 0.0 and rng.random() < invalid_ratio


def invalid_value_for_type(data_type: FieldType) -> Any:
    if data_type in {FieldType.INTEGER, FieldType.FLOAT, FieldType.DECIMAL}:
        return "not-a-number"
    if data_type == FieldType.BOOLEAN:
        return "not-a-boolean"
    if data_type in {FieldType.DATE, FieldType.DATETIME}:
        return "not-a-timestamp"
    return 12345
