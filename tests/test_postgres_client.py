from __future__ import annotations

from collections.abc import Callable, Sequence
from contextlib import ExitStack
from dataclasses import dataclass, replace
import socket
import ssl

import pytest

from test_data_agent.postgres_client import (
    PostgresBudgetExceeded,
    PostgresClient,
    PostgresConnectionError,
    PostgresQueryError,
)
from test_data_agent.postgres_config import (
    PostgresConfig,
    PostgresConfigurationError,
    PostgresProfileLimits,
)
from test_data_agent.postgres_query_builders import PostgresQuery


def query(sql: str) -> PostgresQuery:
    return PostgresQuery(sql)


class FakeCursor:
    def __init__(
        self,
        rows: Sequence[tuple[object, ...]],
        *,
        error: Exception | None = None,
    ) -> None:
        self.description = [("count",)]
        self._rows = list(rows)
        self._error = error
        self.executions: list[tuple[str, Sequence[object]]] = []
        self.fetch_sizes: list[int] = []
        self.closed = False

    def execute(self, sql: str, parameters: Sequence[object]) -> None:
        self.executions.append((sql, parameters))
        if self._error is not None:
            raise self._error

    def fetchmany(self, size: int) -> list[tuple[object, ...]]:
        self.fetch_sizes.append(size)
        if not self._rows:
            return []
        return [self._rows.pop(0)]

    def close(self) -> None:
        self.closed = True


@dataclass(frozen=True)
class FakeDescription:
    name: str
    type_code: object
    null_ok: bool | None = None


@dataclass(frozen=True)
class FakeTypeCode:
    name: str


class FakeConnection:
    def __init__(self, cursors: Sequence[FakeCursor]) -> None:
        self._cursors = list(cursors)
        self.closed = False

    def cursor(self) -> FakeCursor:
        return self._cursors.pop(0)

    def close(self) -> None:
        self.closed = True


class FakeDriver:
    def __init__(self, connection: FakeConnection | Exception) -> None:
        self._connection = connection
        self.connect_kwargs: dict[str, object] = {}

    def connect(self, **kwargs: object) -> FakeConnection:
        self.connect_kwargs = kwargs
        if isinstance(self._connection, Exception):
            raise self._connection
        return self._connection


def postgres_config(
    *,
    limits: PostgresProfileLimits | None = None,
    password_env: str | None = "POSTGRES_TEST_PASSWORD",
) -> PostgresConfig:
    return PostgresConfig(
        source_id="warehouse",
        host="db.example.test",
        port=5432,
        database="analytics",
        user="profiler",
        allowed_schemas=frozenset({"public"}),
        allowed_tables=frozenset({"public.orders"}),
        allowed_columns=frozenset({"public.orders.status"}),
        password_env=password_env,
        statement_timeout_ms=2_000,
        lock_timeout_ms=500,
        limits=limits or PostgresProfileLimits(max_seconds=3.2),
    )


def test_session_forces_read_only_timeouts_and_resolves_password_late() -> None:
    cursor = FakeCursor([(2,)])
    connection = FakeConnection([cursor])
    driver = FakeDriver(connection)
    requested_names: list[str] = []

    def getenv(name: str) -> str | None:
        requested_names.append(name)
        return "database-secret"

    client = PostgresClient(postgres_config(), driver, getenv=getenv)
    assert requested_names == []

    with client.session() as session:
        assert session.fetch_aggregate_dicts(query("SELECT count(*) FROM orders")) == [
            {"count": 2}
        ]

    assert requested_names == ["POSTGRES_TEST_PASSWORD"]
    assert driver.connect_kwargs == {
        "host": "db.example.test",
        "port": 5432,
        "dbname": "analytics",
        "user": "profiler",
        "sslmode": "verify-full",
        "connect_timeout": 4,
        "options": (
            "-c default_transaction_read_only=on "
            "-c statement_timeout=2000 -c lock_timeout=500"
        ),
        "password": "database-secret",
    }
    assert cursor.fetch_sizes == [1, 1]
    assert cursor.closed is True
    assert connection.closed is True


def test_no_row_schema_inspection_returns_only_safe_metadata() -> None:
    cursor = FakeCursor([])
    cursor.description = [
        FakeDescription("order_id", FakeTypeCode("int8"), False),
        FakeDescription("state", FakeTypeCode("text"), True),
        FakeDescription("amount", FakeTypeCode("float8"), True),
        FakeDescription("expedited", FakeTypeCode("bool"), False),
    ]
    connection = FakeConnection([cursor])
    client = PostgresClient(
        postgres_config(password_env=None),
        FakeDriver(connection),
    )

    with client.session() as session:
        columns = session.describe_no_rows(
            query(
                'SELECT "order_id", "state", "amount", "expedited" '
                "FROM safe_relation WHERE FALSE"
            )
        )

    assert [(item.name, item.data_type, item.nullable) for item in columns] == [
        ("order_id", "bigint", False),
        ("state", "text", True),
        ("amount", "double precision", True),
        ("expedited", "boolean", False),
    ]
    assert cursor.fetch_sizes == [1]


def test_no_row_schema_inspection_rejects_unexpected_rows() -> None:
    cursor = FakeCursor([(123,)])
    cursor.description = [FakeDescription("order_id", FakeTypeCode("bigint"))]
    client = PostgresClient(
        postgres_config(password_env=None),
        FakeDriver(FakeConnection([cursor])),
    )

    with client.session() as session:
        with pytest.raises(PostgresQueryError, match="unexpected row"):
            session.describe_no_rows(query("SELECT unexpected"))


@pytest.mark.parametrize("first_method", ["fetch_aggregate_dicts", "describe_no_rows"])
@pytest.mark.parametrize("second_method", ["fetch_aggregate_dicts", "describe_no_rows"])
def test_statement_budget_is_cumulative_across_session(
    first_method: str, second_method: str,
) -> None:
    cursors = [FakeCursor([]), FakeCursor([])]
    if first_method == "describe_no_rows":
        cursors[0].description = []
    connection = FakeConnection(cursors)
    limits = PostgresProfileLimits(max_statements=1)
    client = PostgresClient(
        postgres_config(limits=limits, password_env=None),
        FakeDriver(connection),
    )

    with client.session() as session:
        result = getattr(session, first_method)(query("SELECT 1"))
        assert result == ([] if first_method == "fetch_aggregate_dicts" else ())
        assert session._statements == 1
        with pytest.raises(PostgresBudgetExceeded, match="statement budget"):
            getattr(session, second_method)(query("SELECT 2"))
        assert session._statements == 1

    assert connection._cursors == [cursors[1]]
    assert cursors[1].executions == []


@pytest.mark.parametrize(
    ("limits", "message"),
    [
        (PostgresProfileLimits(max_result_rows=1), "result row budget"),
        (PostgresProfileLimits(max_result_cells=1), "result cell budget"),
    ],
)
def test_result_budgets_fail_closed(
    limits: PostgresProfileLimits,
    message: str,
) -> None:
    cursor = FakeCursor([(1,), (2,)])
    if message == "result cell budget":
        cursor.description = [("left",), ("right",)]
        cursor._rows = [(1, 2)]
    connection = FakeConnection([cursor])
    client = PostgresClient(
        postgres_config(limits=limits, password_env=None),
        FakeDriver(connection),
    )

    with client.session() as session:
        with pytest.raises(PostgresBudgetExceeded, match=message):
            session.fetch_aggregate_dicts(query("SELECT bounded_aggregate"))

    assert cursor.closed is True
    assert connection.closed is True


def test_result_budget_is_cumulative_across_queries() -> None:
    cursors = [FakeCursor([(1,)]), FakeCursor([(2,)])]
    client = PostgresClient(
        postgres_config(
            limits=PostgresProfileLimits(max_result_rows=1),
            password_env=None,
        ),
        FakeDriver(FakeConnection(cursors)),
    )

    with client.session() as session:
        assert session.fetch_aggregate_dicts(query("SELECT first_aggregate")) == [
            {"count": 1}
        ]
        with pytest.raises(PostgresBudgetExceeded, match="result row budget"):
            session.fetch_aggregate_dicts(query("SELECT second_aggregate"))


def test_backend_error_text_is_not_exposed() -> None:
    secret = "source-literal-should-not-escape"
    cursor = FakeCursor([], error=RuntimeError(secret))
    client = PostgresClient(
        postgres_config(password_env=None),
        FakeDriver(FakeConnection([cursor])),
    )

    with client.session() as session:
        with pytest.raises(PostgresQueryError) as error:
            session.fetch_aggregate_dicts(query("SELECT aggregate"))

    assert secret not in str(error.value)
    assert error.value.__cause__ is None


def test_connection_error_text_is_not_exposed() -> None:
    secret = "password=source-literal-should-not-escape"
    client = PostgresClient(
        postgres_config(password_env=None),
        FakeDriver(RuntimeError(secret)),
    )

    with pytest.raises(PostgresConnectionError) as error:
        with client.session():
            pass

    assert secret not in str(error.value)
    assert error.value.__cause__ is None
    assert error.value.__context__ is None


@pytest.mark.parametrize("backend,hint", [
    (TimeoutError("private endpoint"), "timeout"),
    (ConnectionRefusedError("private endpoint"), "connection refused"),
    (socket.gaierror("private endpoint"), "name resolution"),
    (ssl.SSLError("private endpoint"), "TLS negotiation"),
])
def test_connection_failure_categories_are_static(backend, hint):
    client = PostgresClient(postgres_config(password_env=None), FakeDriver(backend))
    with pytest.raises(PostgresConnectionError) as caught:
        with client.session():
            pytest.fail("connection unexpectedly succeeded")
    assert hint in str(caught.value)
    assert "private endpoint" not in str(caught.value)
    assert caught.value.__context__ is None


@pytest.mark.parametrize("state,hint", [
    ("28000", "authorization rejected"), ("28P01", "authentication rejected"),
    ("3D000", "database unavailable"), ("42501", "permission denied"),
    ("private-state", None), ([], None),
])
def test_connection_sqlstate_allowlist(state, hint):
    backend = RuntimeError("private endpoint and password")
    backend.sqlstate = state
    client = PostgresClient(postgres_config(password_env=None), FakeDriver(backend))
    with pytest.raises(PostgresConnectionError) as caught:
        with client.session():
            pytest.fail("connection unexpectedly succeeded")
    message = str(caught.value)
    assert "private" not in message
    assert caught.value.__context__ is None
    if hint is None:
        assert message == "PostgreSQL connection failed"
    else:
        assert hint in message


def test_deadline_is_checked_before_next_statement() -> None:
    now = 0.0

    def clock() -> float:
        return now

    cursors = [FakeCursor([]), FakeCursor([])]
    connection = FakeConnection(cursors)
    client = PostgresClient(
        postgres_config(
            limits=PostgresProfileLimits(max_seconds=1.0),
            password_env=None,
        ),
        FakeDriver(connection),
        clock=clock,
    )

    with client.session() as session:
        assert session.fetch_aggregate_dicts(query("SELECT 1")) == []
        now = 1.0
        with pytest.raises(PostgresBudgetExceeded, match="session deadline"):
            session.fetch_aggregate_dicts(query("SELECT 2"))

    assert cursors[1].executions == []


def test_missing_password_environment_variable_fails_before_connect() -> None:
    driver = FakeDriver(FakeConnection([]))
    client = PostgresClient(postgres_config(), driver, getenv=lambda _name: None)

    with pytest.raises(PostgresConnectionError, match="environment variable"):
        with client.session():
            pass

    assert driver.connect_kwargs == {}


def test_raw_sql_is_rejected_before_cursor_execution() -> None:
    cursor = FakeCursor([])
    client = PostgresClient(
        postgres_config(password_env=None),
        FakeDriver(FakeConnection([cursor])),
    )

    with client.session() as session:
        with pytest.raises(TypeError, match="trusted PostgresQuery"):
            session.fetch_aggregate_dicts("SELECT arbitrary_sql")  # type: ignore[arg-type]

    assert cursor.executions == []


@pytest.mark.parametrize("mode", ["require", "verify-ca", "disable"])
def test_weak_tls_rejected_before_credential_resolution_or_connect(mode: str) -> None:
    driver = FakeDriver(FakeConnection([]))
    requested_names: list[str] = []

    def getenv(name: str) -> str | None:
        requested_names.append(name)
        return "synthetic-password"

    client = PostgresClient(
        replace(postgres_config(), sslmode=mode), driver, getenv=getenv
    )
    with pytest.raises(PostgresConfigurationError, match="ALLOW_INSECURE"):
        with client.session():
            pass
    assert requested_names == []
    assert driver.connect_kwargs == {}


@pytest.mark.parametrize("precision,scale,expected", [(38, 6, "numeric(38,6)"),
    (None, None, "numeric"), (8, 9, None), (True, 0, None)])
def test_no_row_numeric_metadata_retains_only_valid_declared_shape(precision, scale, expected):
    from types import SimpleNamespace

    cursor = FakeCursor([])
    cursor.description = [SimpleNamespace(name="amount", type_code=FakeTypeCode("numeric"),
        precision=precision, scale=scale, null_ok=True)]
    client = PostgresClient(postgres_config(password_env=None),
        FakeDriver(FakeConnection([cursor])))
    with client.session() as session:
        if expected is None:
            with pytest.raises(PostgresQueryError):
                session.describe_no_rows(query("SELECT amount FROM safe_relation WHERE FALSE"))
        else:
            result = session.describe_no_rows(query("SELECT amount FROM safe_relation WHERE FALSE"))
            assert result[0].data_type == expected
    assert cursor.closed
    assert cursor.fetch_sizes in ([1], [])


class RecordingAdmissionConnection(FakeConnection):
    def __init__(self, cursors: Sequence[FakeCursor], on_cursor: Callable[[], None]) -> None:
        super().__init__(cursors)
        self._on_cursor = on_cursor

    def cursor(self) -> FakeCursor:
        self._on_cursor()
        return super().cursor()


@pytest.mark.parametrize("method", ["fetch_aggregate_dicts", "describe_no_rows"])
@pytest.mark.parametrize(("state", "error", "message"), [
    ("malformed", TypeError, "PostgreSQL execution requires a trusted PostgresQuery"),
    ("unopened", PostgresConnectionError, "PostgreSQL session is not open"),
    ("deadline", PostgresBudgetExceeded, "PostgreSQL session deadline exceeded"),
    ("statements", PostgresBudgetExceeded, "PostgreSQL statement budget exceeded"),
])
def test_public_query_admission_failure_order(
    method: str, state: str, error: type[Exception], message: str,
) -> None:
    events: list[str] = []
    now = 0.0

    def clock() -> float:
        events.append("clock")
        return now

    cursor = FakeCursor([])
    connection = FakeConnection([cursor])
    driver = FakeDriver(connection)
    client = PostgresClient(
        postgres_config(limits=PostgresProfileLimits(max_statements=1, max_seconds=1.0),
                        password_env=None),
        driver, clock=clock,
    )
    session = client.session()
    opened = state in {"deadline", "statements"}
    with ExitStack() as stack:
        if opened:
            stack.enter_context(session)
            session._statements = 1
        if state == "deadline":
            now = 1.0  # Deadline precedes the already exhausted statement limit.
        events.clear()
        supplied = object() if state == "malformed" else query("SELECT fictional_aggregate")
        with pytest.raises(error) as caught:
            getattr(session, method)(supplied)
        assert str(caught.value) == message
        assert caught.value.__cause__ is None
        assert caught.value.__context__ is None
        assert events == (["clock"] if opened else [])
        assert session._statements == (1 if opened else 0)
        assert session._result_rows == session._result_cells == 0
        assert connection._cursors == [cursor]
        assert cursor.executions == []
        assert bool(driver.connect_kwargs) is opened


@pytest.mark.parametrize("method", ["fetch_aggregate_dicts", "describe_no_rows"])
def test_public_query_admission_keeps_late_deadline_and_failed_execute(
    method: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    events: list[tuple[str, int]] = []

    def clock() -> float:
        events.append(("clock", session._statements))
        return 0.0

    cursor = FakeCursor([], error=RuntimeError("fictional backend failure"))
    connection = RecordingAdmissionConnection(
        [cursor], lambda: events.append(("cursor", session._statements)))
    client = PostgresClient(postgres_config(password_env=None),
                            FakeDriver(connection), clock=clock)
    session = client.session()
    with session:
        events.clear()
        original_deadline = session._check_deadline

        def deadline() -> None:
            events.append(("deadline", session._statements))
            original_deadline()

        def existing_attribute(_query: PostgresQuery) -> None:
            raise AssertionError("existing session attribute must not be used")

        monkeypatch.setattr(session, "_check_deadline", deadline)
        monkeypatch.setattr(session, "_admit_profile_query", existing_attribute, raising=False)
        with pytest.raises(PostgresQueryError) as caught:
            getattr(session, method)(query("SELECT fictional_aggregate"))
        assert str(caught.value) == "PostgreSQL profiling query failed"
        assert caught.value.__cause__ is None
        assert caught.value.__suppress_context__ is True
        assert events == [("deadline", 0), ("clock", 0), ("cursor", 1)]
        assert session._statements == 1
        assert session._result_rows == session._result_cells == 0
        assert len(cursor.executions) == 1
        assert cursor.closed is True
    assert connection.closed is True

