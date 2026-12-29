"""Private bounded PostgreSQL CREATE TABLE metadata grammar; never executes SQL."""

from __future__ import annotations

import re
from dataclasses import dataclass, field as dataclass_field

from test_data_agent.core.limits import GenerationBudget, max_input_cell_chars, max_input_cells


_CODES = frozenset({
    "invalid_options", "byte_limit", "token_limit", "name_limit", "number_limit",
    "table_limit", "column_limit", "comparison_limit", "unsupported_syntax",
    "unsupported_constraint", "unsupported_type", "invalid_schema", "safety_conflict",
    "key_domain", "deadline", "malformed_input",
})


class DdlImportError(ValueError):
    """Fixed value-free failure; never retain source text or parser exceptions."""

    def __init__(self, code: str) -> None:
        self.code = code if type(code) is str and code in _CODES else "invalid_options"
        super().__init__(f"PostgreSQL DDL import refused: {self.code}")


@dataclass(frozen=True, slots=True)
class DdlLimits:
    max_bytes: int = 65536
    max_tokens: int = 8192
    max_tables: int = 16
    max_columns: int = 128
    max_name_chars: int = 64
    max_number_chars: int = 64
    max_comparisons: int = 256

    def __post_init__(self) -> None:
        ceilings = (65536, 8192, 16, 128, 64, 64, 256)
        for value, ceiling in zip((self.max_bytes, self.max_tokens, self.max_tables,
                                  self.max_columns, self.max_name_chars,
                                  self.max_number_chars, self.max_comparisons), ceilings):
            if type(value) is not int or not 1 <= value <= ceiling:
                raise DdlImportError("invalid_options")


@dataclass(frozen=True)
class DdlCheck:
    field: str
    operator: str
    number: str = dataclass_field(repr=False)


@dataclass
class DdlColumn:
    name: str
    kind: str
    arguments: tuple[int, ...] = ()
    not_null: bool = False
    primary: bool = False
    unique: bool = False
    reference: tuple[str, str] | None = None


@dataclass
class DdlTable:
    name: str
    columns: list[DdlColumn] = dataclass_field(default_factory=list)
    primary: str | None = None
    unique: list[str] = dataclass_field(default_factory=list)
    foreign: list[tuple[str, str, str]] = dataclass_field(default_factory=list)
    checks: list[DdlCheck] = dataclass_field(default_factory=list)
    labels: set[str] = dataclass_field(default_factory=set)


# Anchored linear tokenization; no regex backtracking over arbitrary expressions.
_TOKEN = re.compile(r"[ \t\r\n\f\v]+|[A-Za-z_][A-Za-z0-9_]*|[0-9]+(?:\.[0-9]+)?|>=|<=|[(),;=+\-]")
_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_RESERVED = frozenset("""
all analyse analyze and any array as asc asymmetric authorization binary both
case cast check collate collation column concurrently constraint create cross
current_catalog current_date current_role current_schema current_time
current_timestamp current_user default deferrable desc distinct do else end
except false fetch for foreign freeze from full grant group having ilike in
initially inner intersect into is isnull join lateral leading left like limit
localtime localtimestamp natural not notnull null offset on only or order outer
overlaps placing primary references returning right select session_user similar
some symmetric table tablesample then to trailing true union unique user using
variadic verbose when where window with
""".split())
_NUMBER = re.compile(r"[0-9]+(?:\.[0-9]+)?\Z")


def parse_ddl(data: bytes, limits: DdlLimits, budget: GenerationBudget) -> list[DdlTable]:
    if type(data) is not bytes or not data:
        raise DdlImportError("malformed_input")
    if len(data) > limits.max_bytes:
        raise DdlImportError("byte_limit")
    malformed = False
    try:
        text = data.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        malformed = True
    if malformed:
        raise DdlImportError("malformed_input")
    budget.check("DDL tokenization")
    tokens: list[str] = []
    index = 0
    while index < len(text):
        budget.check("DDL tokenization")
        match = _TOKEN.match(text, index)
        if match is None:
            raise DdlImportError("unsupported_syntax")
        token = match.group()
        index = match.end()
        if token.isspace():
            continue
        if len(tokens) >= min(limits.max_tokens, max_input_cells()):
            raise DdlImportError("token_limit")
        if _NAME.fullmatch(token):
            if len(token) > min(limits.max_name_chars, max_input_cell_chars(), 63):
                raise DdlImportError("name_limit")
        elif _NUMBER.fullmatch(token) and len(token) > min(limits.max_number_chars, max_input_cell_chars()):
            raise DdlImportError("number_limit")
        tokens.append(token.lower())
    return _Parser(tokens, limits, budget).parse()


class _Parser:
    def __init__(self, tokens: list[str], limits: DdlLimits, budget: GenerationBudget) -> None:
        self.tokens = tokens
        self.limits = limits
        self.budget = budget
        self.index = 0
        self.columns = 0
        self.comparisons = 0

    def peek(self) -> str:
        self.budget.check("DDL parsing")
        return self.tokens[self.index] if self.index < len(self.tokens) else ""

    def take(self) -> str:
        token = self.peek()
        if not token:
            raise DdlImportError("unsupported_syntax")
        self.index += 1
        return token

    def accept(self, expected: str) -> bool:
        if self.peek() == expected:
            self.index += 1
            return True
        return False

    def require(self, expected: str) -> None:
        if not self.accept(expected):
            raise DdlImportError("unsupported_syntax")

    def name(self) -> str:
        name = self.take()
        if not _NAME.fullmatch(name) or name in _RESERVED:
            raise DdlImportError("unsupported_syntax")
        return name

    def one_name(self) -> str:
        self.require("(")
        name = self.name()
        if self.peek() == ",":
            raise DdlImportError("unsupported_constraint")
        self.require(")")
        return name

    def positive_argument(self) -> int:
        value = self.take()
        if not value.isascii() or not value.isdigit() or len(value) > 3:
            raise DdlImportError("unsupported_type")
        return int(value)

    def parse(self) -> list[DdlTable]:
        tables: list[DdlTable] = []
        while self.peek():
            if len(tables) >= self.limits.max_tables:
                raise DdlImportError("table_limit")
            self.require("create")
            self.require("table")
            table = DdlTable(self.name())
            self.require("(")
            self.item(table)
            while self.accept(","):
                self.item(table)
            self.require(")")
            self.require(";")
            tables.append(table)
        if not tables:
            raise DdlImportError("malformed_input")
        return tables

    def label(self, table: DdlTable) -> bool:
        if not self.accept("constraint"):
            return False
        label = self.name()
        if label in table.labels:
            raise DdlImportError("invalid_schema")
        table.labels.add(label)
        return True

    def item(self, table: DdlTable) -> None:
        labelled = self.label(table)
        token = self.peek()
        if token == "primary":
            self.take()
            self.require("key")
            if table.primary is not None:
                raise DdlImportError("invalid_schema")
            table.primary = self.one_name()
        elif token == "unique":
            self.take()
            table.unique.append(self.one_name())
        elif token == "foreign":
            self.take()
            self.require("key")
            child = self.one_name()
            self.require("references")
            parent = self.name()
            table.foreign.append((child, parent, self.one_name()))
        elif token == "check":
            self.check(table)
        elif labelled:
            raise DdlImportError("unsupported_constraint")
        else:
            self.column(table)

    def column(self, table: DdlTable) -> None:
        self.columns += 1
        if self.columns > self.limits.max_columns:
            raise DdlImportError("column_limit")
        name, kind = self.name(), self.name()
        arguments: tuple[int, ...] = ()
        if kind in {"numeric", "decimal"}:
            self.require("(")
            precision = self.positive_argument()
            self.require(",")
            scale = self.positive_argument()
            self.require(")")
            if not 1 <= precision <= 38 or not 0 <= scale <= precision:
                raise DdlImportError("unsupported_type")
            arguments = (precision, scale)
        elif kind == "varchar":
            self.require("(")
            length = self.positive_argument()
            self.require(")")
            if not 1 <= length <= min(256, max_input_cell_chars()):
                raise DdlImportError("unsupported_type")
            arguments = (length,)
        elif kind == "text" and max_input_cell_chars() < 32:
            raise DdlImportError("unsupported_type")
        elif kind == "double":
            self.require("precision")
        elif kind == "timestamp":
            if self.accept("without"):
                self.require("time")
                self.require("zone")
        elif kind not in {"smallint", "integer", "int", "bigint", "real", "text", "boolean", "date"}:
            raise DdlImportError("unsupported_type")
        column = DdlColumn(name, "integer" if kind == "int" else kind, arguments)
        seen: set[str] = set()
        while self.peek() not in {",", ")", ""}:
            self.label(table)
            modifier = self.take()
            if modifier in seen and modifier != "check":
                raise DdlImportError("invalid_schema")
            seen.add(modifier)
            if modifier == "not":
                self.require("null")
                column.not_null = True
            elif modifier == "primary":
                self.require("key")
                column.primary = True
                column.not_null = True
            elif modifier == "unique":
                column.unique = True
            elif modifier == "references":
                parent = self.name()
                column.reference = (parent, self.one_name())
            elif modifier == "check":
                self.index -= 1
                self.check(table)
            else:
                raise DdlImportError("unsupported_constraint")
        table.columns.append(column)

    def check(self, table: DdlTable) -> None:
        self.require("check")
        self.require("(")
        while True:
            self.comparisons += 1
            if self.comparisons > self.limits.max_comparisons:
                raise DdlImportError("comparison_limit")
            name = self.name()
            operator = self.take()
            if operator not in {">=", "<=", "="}:
                raise DdlImportError("unsupported_constraint")
            sign = "-" if self.accept("-") else ""
            if not sign:
                self.accept("+")
            number = self.take()
            if _NUMBER.fullmatch(number) is None:
                raise DdlImportError("unsupported_constraint")
            table.checks.append(DdlCheck(name, operator, sign + number))
            if not self.accept("and"):
                break
        self.require(")")
