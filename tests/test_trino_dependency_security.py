"""Keep Trino installs on the reviewed standard-library JSON boundary."""
import json
from pathlib import Path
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
