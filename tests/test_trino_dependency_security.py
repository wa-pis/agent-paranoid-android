"""Keep Trino installs on the reviewed standard-library JSON boundary."""
import json
import base64
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
import tomllib

from packaging.requirements import Requirement
import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("extra", ["trino", "all"])
def test_trino_extras_exclude_orjson_clients_and_preserve_requests_floor(extra):
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    requirements = {
        requirement.name: requirement
        for text in project["optional-dependencies"][extra]
        for requirement in [Requirement(text)]
    }
    assert "0.335.0" in requirements["trino"].specifier
    assert "0.330.0" in requirements["trino"].specifier
    assert "0.336.0" not in requirements["trino"].specifier
    assert "0.340.0" not in requirements["trino"].specifier
    assert "2.32.4" in requirements["requests"].specifier
    assert "2.32.3" not in requirements["requests"].specifier


def test_locked_dependency_graph_excludes_orjson():
    packages = tomllib.loads((ROOT / "uv.lock").read_text())["package"]
    assert all(package["name"] != "orjson" for package in packages)
    assert all(
        dependency["name"] != "orjson"
        for package in packages
        for dependency in package.get("dependencies", [])
    )


def test_installed_trino_uses_standard_json_and_keeps_distinct_untrusted_keys():
    client = pytest.importorskip("trino.client")
    assert client.json is json
    # This fictional hash-collision pair must retain two distinct keys.
    payload = '{"admin":false,"group:tkim2bobgfja6gmln7n":true}'
    assert client.json.loads(payload) == {
        "admin": False, "group:tkim2bobgfja6gmln7n": True,
    }
    assert client.json.loads('{"columns":[],"data":[]}') == {
        "columns": [], "data": [],
    }
    with pytest.raises(ValueError):
        client.json.loads('{"data":')


def test_concurrent_trino_results_negotiate_uncompressed_json(monkeypatch):
    requests = pytest.importorskip("requests")
    client = pytest.importorskip("trino.client")
    dbapi = pytest.importorskip("trino.dbapi")
    constants = pytest.importorskip("trino.constants")
    if not hasattr(constants, "HEADER_ENCODING"):
        pytest.skip("installed client predates spooling")
    from test_data_agent.trino_client import TrinoClient
    from tests.test_trino_client import client_config

    class ForbiddenDecoder:
        def decompress(self, *_):
            raise AssertionError("compressed decoder must not run")

    monkeypatch.setattr(client.ZStdQueryDataDecoder, "zstd_decompressor", ForbiddenDecoder())
    columns = [{"name": "amount", "type": "bigint",
                "typeSignature": {"rawType": "bigint", "arguments": []}}]

    def response(data):
        result = requests.Response()
        result.status_code = 200
        result._content = json.dumps({"id": "fictional", "stats": {},
            "infoUri": "https://fictional.invalid/query", "columns": columns,
            "data": data}).encode()
        return result

    class OfflineSession(requests.Session):
        def post(self, url, **kwargs):
            assert kwargs["headers"][constants.HEADER_ENCODING] == "json"
            result = response([])
            payload = result.json()
            payload["nextUri"] = "https://fictional.invalid/next"
            result._content = json.dumps(payload).encode()
            return result

        def get(self, url, **kwargs):
            return response({"encoding": "json", "segments": [{
                "type": "inline", "data": base64.b64encode(b"[[1]]").decode(),
                "metadata": {"rowOffset": 0, "rowsCount": 1, "segmentSize": 5},
            }]})

    def connect(**kwargs):
        return dbapi.Connection(http_session=OfflineSession(), **kwargs)

    driver = SimpleNamespace(dbapi=SimpleNamespace(connect=connect), constants=constants)

    def fetch():
        return TrinoClient(config=client_config(), driver=driver).fetch_dicts(
            "SELECT amount FROM lake.safe.orders LIMIT 1")

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(fetch) for _ in range(2)]
        assert [future.result(timeout=5) for future in futures] == [
            [{"amount": 1}], [{"amount": 1}],
        ]
