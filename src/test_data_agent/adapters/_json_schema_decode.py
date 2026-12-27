"""Private bounded decoding for the proposed JSON Schema metadata importer."""

from __future__ import annotations

import codecs
import json
import math
from collections.abc import Iterator
from dataclasses import dataclass
from itertools import chain
from typing import Any, NoReturn

from test_data_agent.core.limits import DeadlineBudget, GenerationLimitError


_ERROR_CODES = frozenset({
    "malformed_input", "byte_limit", "depth_limit", "node_limit", "number_limit",
    "duplicate_key", "deadline", "invalid_limits", "unsupported_schema",
    "invalid_options", "property_limit", "name_limit", "safety_conflict",
})
_CHUNK_SIZE = 4096


class JsonSchemaImportError(ValueError):
    """A value-free refusal, with no input-derived exception text."""

    def __init__(self, code: str, index: int | None = None) -> None:
        self.code = code if type(code) is str and code in _ERROR_CODES else "invalid_options"
        self.index = index if type(index) is int and 0 <= index <= 4096 else None
        super().__init__(f"JSON Schema import refused: {self.code}")


@dataclass(frozen=True, slots=True)
class JsonSchemaLimits:
    """Explicit request limits that may only narrow the fixed import ceilings."""

    max_bytes: int = 262144
    max_depth: int = 8
    max_nodes: int = 4096
    max_properties: int = 128
    max_name_chars: int = 64
    max_number_chars: int = 64

    def __post_init__(self) -> None:
        for value, ceiling in (
            (self.max_bytes, 262144),
            (self.max_depth, 8),
            (self.max_nodes, 4096),
            (self.max_properties, 128),
            (self.max_name_chars, 64),
            (self.max_number_chars, 64),
        ):
            if type(value) is not int or not 1 <= value <= ceiling:
                raise JsonSchemaImportError("invalid_limits")


def _check_budget(budget: DeadlineBudget, stage: str) -> None:
    expired = False
    try:
        budget.check(stage)
    except GenerationLimitError:
        expired = True
    if expired:
        # Raise outside the handler: the nested error must not be retained.
        raise JsonSchemaImportError("deadline")


def _decode_utf8(data: bytes, budget: DeadlineBudget) -> str:
    decoder = codecs.getincrementaldecoder("utf-8")(errors="strict")
    chunks: list[str] = []
    malformed = False
    try:
        for start in range(0, len(data), _CHUNK_SIZE):
            _check_budget(budget, "JSON Schema UTF-8 decoding")
            chunks.append(decoder.decode(data[start:start + _CHUNK_SIZE]))
        _check_budget(budget, "JSON Schema UTF-8 decoding")
        chunks.append(decoder.decode(b"", final=True))
    except UnicodeDecodeError:
        malformed = True
    if malformed:
        raise JsonSchemaImportError("malformed_input")
    _check_budget(budget, "JSON Schema UTF-8 decoding")
    text = "".join(chunks)
    _check_budget(budget, "JSON Schema UTF-8 decoding")
    return text


def _admit_depth(text: str, limits: JsonSchemaLimits, budget: DeadlineBudget) -> None:
    stack: list[str] = []
    in_string = False
    escaped = False
    for start in range(0, len(text), _CHUNK_SIZE):
        _check_budget(budget, "JSON Schema structural scan")
        for character in text[start:start + _CHUNK_SIZE]:
            if in_string:
                if escaped:
                    escaped = False
                elif character == "\\":
                    escaped = True
                elif character == '"':
                    in_string = False
                continue
            if character == '"':
                in_string = True
            elif character in "[{":
                stack.append(character)
                if len(stack) > limits.max_depth:
                    raise JsonSchemaImportError("depth_limit")
            elif character in "]}":
                if not stack or (stack.pop(), character) not in (("[", "]"), ("{", "}")):
                    raise JsonSchemaImportError("malformed_input")
    _check_budget(budget, "JSON Schema structural scan")
    if stack or in_string:
        raise JsonSchemaImportError("malformed_input")


def _parse_json(text: str, limits: JsonSchemaLimits, budget: DeadlineBudget) -> Any:
    def admit_number(token: str) -> None:
        _check_budget(budget, "JSON Schema numeric token admission")
        # JSON's numeric scanner only supplies ASCII tokens here.
        if len(token) > limits.max_number_chars:
            raise JsonSchemaImportError("number_limit")

    def parse_integer(token: str) -> int:
        admit_number(token)
        value = int(token)
        _check_budget(budget, "JSON Schema numeric conversion")
        return value

    def parse_float(token: str) -> float:
        admit_number(token)
        value = float(token)
        if not math.isfinite(value):
            raise JsonSchemaImportError("malformed_input")
        _check_budget(budget, "JSON Schema numeric conversion")
        return value

    def reject_constant(_token: str) -> NoReturn:
        _check_budget(budget, "JSON Schema numeric token admission")
        raise JsonSchemaImportError("malformed_input")

    def object_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            _check_budget(budget, "JSON Schema duplicate key scan")
            if key in result:
                raise JsonSchemaImportError("duplicate_key")
            result[key] = value
        return result

    _check_budget(budget, "JSON Schema JSON decoding")
    failure: str | None = None
    payload: Any = None
    try:
        payload = json.loads(
            text, object_pairs_hook=object_pairs, parse_int=parse_integer,
            parse_float=parse_float, parse_constant=reject_constant,
        )
    except JsonSchemaImportError as error:
        failure = error.code
    except (ValueError, RecursionError, OverflowError):
        failure = "malformed_input"
    if failure is not None:
        raise JsonSchemaImportError(failure)
    _check_budget(budget, "JSON Schema JSON decoding")
    return payload


def _admit_nodes(payload: Any, limits: JsonSchemaLimits, budget: DeadlineBudget) -> None:
    # Iterator frames keep additional traversal memory bounded by admitted depth.
    pending: list[Iterator[Any]] = [iter((payload,))]
    count = 0
    while pending:
        _check_budget(budget, "JSON Schema decoded node scan")
        try:
            node = next(pending[-1])
        except StopIteration:
            pending.pop()
            continue
        count += 1
        if count > limits.max_nodes:
            raise JsonSchemaImportError("node_limit")
        if isinstance(node, dict):
            # Every key and value counts, as does the object itself.
            pending.append(iter(chain.from_iterable(node.items())))
        elif isinstance(node, list):
            pending.append(iter(node))
    _check_budget(budget, "JSON Schema decoded node scan")


def _decode_json_schema(
    data: bytes, *, limits: JsonSchemaLimits, budget: DeadlineBudget,
) -> Any:
    """Decode bounded JSON without I/O, mapping, generation or partial returns."""
    _check_budget(budget, "JSON Schema byte admission")
    if type(data) is not bytes:
        raise JsonSchemaImportError("malformed_input")
    if type(limits) is not JsonSchemaLimits:
        raise JsonSchemaImportError("invalid_limits")
    if len(data) > limits.max_bytes:
        raise JsonSchemaImportError("byte_limit")
    text = _decode_utf8(data, budget)
    _admit_depth(text, limits, budget)
    payload = _parse_json(text, limits, budget)
    _admit_nodes(payload, limits, budget)
    _check_budget(budget, "JSON Schema import completion")
    return payload
