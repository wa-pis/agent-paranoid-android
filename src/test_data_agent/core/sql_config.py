"""Pure component-value parsing shared by SQL adapter configuration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar


TextDefault = TypeVar("TextDefault", bound=str | None)


@dataclass(frozen=True, slots=True)
class SqlConfigParser:
    """Bind value-free adapter diagnostics without retaining environment values."""

    error_type: type[ValueError]
    jdbc_name: str

    def resolve_text(
        self,
        raw_value: str | None,
        jdbc_value: str | None,
        default: TextDefault,
        *,
        normalize: Callable[[str], str] | None = None,
        case_insensitive: bool = False,
    ) -> str | TextDefault:
        if raw_value is None:
            return jdbc_value if jdbc_value is not None else default
        value = raw_value.strip()
        if normalize is not None:
            value = normalize(value)
        if jdbc_value is not None:
            left = value.casefold() if case_insensitive else value
            right = jdbc_value.casefold() if case_insensitive else jdbc_value
            if left != right:
                raise self.error_type(
                    f"{self.jdbc_name} conflicts with explicit component configuration"
                )
        return value

    def boolean(self, raw_value: str | None, name: str) -> bool:
        if raw_value is None:
            return False
        normalized = raw_value.strip().lower()
        if normalized in {"1", "true", "yes", "on"}:
            return True
        if normalized in {"0", "false", "no", "off"}:
            return False
        raise self.error_type(f"{name} must be a boolean")
