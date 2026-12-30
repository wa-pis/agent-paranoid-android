"""Pure normalization shared by bounded SQL aggregate profilers."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from test_data_agent.profiling.numeric_shape import shape_prevalence


@dataclass(frozen=True, slots=True)
class ColumnAggregateCounts:
    row_count: int
    non_null_count: int
    distinct_count: int

    def profile_fields(self) -> dict[str, object]:
        null_count = self.row_count - self.non_null_count
        return {
            "non_null_count": self.non_null_count,
            "null_count": null_count,
            "null_ratio": null_count / self.row_count if self.row_count else 0.0,
            "approx_distinct_count": self.distinct_count,
        }


@dataclass(frozen=True, slots=True)
class SqlAggregateNormalizer:
    error_type: type[Exception]
    source_label: str

    def non_negative_int(self, value: object, label: str) -> int:
        if type(value) is not int or value < 0:
            raise self.error_type(f"{self.source_label} {label} is invalid")
        return value

    def positive_int(self, value: object, label: str) -> int:
        result = self.non_negative_int(value, label)
        if result == 0:
            raise self.error_type(f"{self.source_label} {label} is invalid")
        return result

    def column_counts(
        self, summary: Mapping[str, object], row_count: int, *, label_prefix: str = "",
    ) -> ColumnAggregateCounts:
        summary_row_count = self.non_negative_int(summary.get("row_count"), f"{label_prefix}row count")
        non_null_count = self.non_negative_int(summary.get("non_null_count"), f"{label_prefix}non-null count")
        distinct_count = self.non_negative_int(summary.get("distinct_count"), f"{label_prefix}distinct count")
        if summary_row_count != row_count or non_null_count > row_count or distinct_count > non_null_count:
            raise self.error_type(f"{self.source_label} {label_prefix}aggregate counts are invalid")
        return ColumnAggregateCounts(row_count, non_null_count, distinct_count)

    def numeric_shape(
        self, summary: Mapping[str, object], non_null_count: int,
        *, parse_bool: Callable[[object], bool],
    ) -> dict[str, object] | None:
        # Boolean encodings are adapter-specific. Preserve their validation order.
        has_negative = parse_bool(summary.get("has_negative"))
        has_positive = parse_bool(summary.get("has_positive"))
        magnitude = summary.get("max_abs_magnitude")
        prevalence = shape_prevalence(summary, non_null_count)
        if magnitude is not None and (has_negative or has_positive) or prevalence.get("zero_ratio") == 1.0:
            return {
                "max_abs_magnitude": self.bounded_magnitude(magnitude) if magnitude is not None else 0,
                "has_negative": has_negative,
                "has_positive": has_positive,
                **prevalence,
            }
        return None

    def bounded_magnitude(self, value: object) -> int:
        if type(value) is not int or not -308 <= value <= 307:
            raise self.error_type(f"{self.source_label} numeric magnitude is invalid")
        return value
