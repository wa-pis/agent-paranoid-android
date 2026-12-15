"""Shared, bounded JDBC text parsing; adapters retain connection policy."""

from __future__ import annotations

import re
from urllib.parse import parse_qsl


def validate_jdbc_url_text(value: str, max_bytes: int) -> None:
    if (
        not value
        or len(value.encode("utf-8")) > max_bytes
        or value != value.strip()
        or any(character in value for character in "\r\n\t\\")
    ):
        raise ValueError
    index = 0
    while index < len(value):
        if value[index] == "%":
            if index + 2 >= len(value) or not re.fullmatch(
                r"[0-9A-Fa-f]{2}", value[index + 1 : index + 3]
            ):
                raise ValueError
            index += 3
            continue
        index += 1


def unique_jdbc_properties(query: str) -> dict[str, str]:
    if not query:
        return {}
    pairs = parse_qsl(
        query,
        keep_blank_values=True,
        strict_parsing=True,
        encoding="utf-8",
        errors="strict",
    )
    properties: dict[str, str] = {}
    for name, value in pairs:
        if name in properties:
            raise ValueError
        properties[name] = value
    return properties
