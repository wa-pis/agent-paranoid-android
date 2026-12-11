"""Static source inventory must not confuse lazy/typing edges with eager cycles."""
from pathlib import Path

import pytest

from scripts.inventory_imports import cyclic_components, inventory, main


def write(package: Path, name: str, source: str) -> None:
    path = package / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source)


def test_relative_submodule_import_does_not_invent_package_cycle(tmp_path):
    package = tmp_path / "fictional"
    write(package, "__init__.py", "from .worker import run\n")
    write(package, "worker.py", "from . import helper\ndef run(): pass\n")
    write(package, "helper.py", "raise RuntimeError('must never execute source')\n")
    graph = inventory(package)
    assert graph.eager["fictional"] == {"fictional.worker"}
    assert graph.eager["fictional.worker"] == {"fictional.helper"}
    assert cyclic_components(graph.eager) == []
    assert inventory(package) == graph
    write(package, "helper.py", "# changed metadata\n")
    assert inventory(package).source_digest != graph.source_digest


def test_lazy_typing_and_eager_edges_remain_distinct(tmp_path):
    package = tmp_path / "fictional"
    write(package, "a.py", """from . import b
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from . import c
else:
    from . import d
async def later():
    from . import c
""")
    write(package, "b.py", "from . import a\n")
    write(package, "c.py", "from . import a\n")
    write(package, "d.py", "")
    graphs = inventory(package)
    assert graphs.eager["fictional.a"] == {"fictional.b", "fictional.d"}
    assert graphs.deferred["fictional.a"] == {"fictional.c"}
    assert graphs.typing["fictional.a"] == {"fictional.c"}
    assert cyclic_components(graphs.eager) == [["fictional.a", "fictional.b"]]
    combined = {name: graphs.eager[name] | graphs.deferred[name] for name in graphs.eager}
    assert cyclic_components(combined) == [["fictional.a", "fictional.b", "fictional.c"]]


def test_self_cycle_and_disconnected_components_are_sorted():
    assert cyclic_components({"z": {"z"}, "b": {"a"}, "a": {"b"}, "c": set()}) == [
        ["a", "b"], ["z"],
    ]


def test_missing_sources_do_not_report_an_empty_acyclic_package(tmp_path):
    with pytest.raises(ValueError, match="no Python sources"):
        inventory(tmp_path / "absent")


def test_cli_rejects_missing_sources_with_a_summary(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["inventory", "--root", str(tmp_path)])
    with pytest.raises(SystemExit) as failure:
        main()
    assert failure.value.code == 2
    assert capsys.readouterr().err == "cannot inventory Python package sources\n"
