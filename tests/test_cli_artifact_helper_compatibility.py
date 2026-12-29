"""Internal helper defaults preserve replacement while CLI opts out explicitly."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.generation import generate_dataset
from test_data_agent.io.commands import profile_example_artifacts
from test_data_agent.io.workflows import write_csv_profile_artifact
from test_data_agent.postgres_sql_export import write_postgres_sql


@pytest.mark.parametrize("helper", ["csv-profile", "folder-profile", "sql-export"])
@pytest.mark.parametrize("permission", ["omitted", "refuse", "replace"])
def test_internal_file_helpers_retain_omitted_overwrite_default(
    tmp_path: Path, helper: str, permission: str,
) -> None:
    source = tmp_path / "source"
    source.mkdir()
    csv = source / "widgets.csv"
    csv.write_bytes(b"quantity\n4\n5\n6\n")
    before = csv.read_bytes()
    spec = DatasetSpec.model_validate({
        "entities": [{"name": "widgets", "row_count": 3, "fields": [
            {"name": "quantity", "data_type": "integer"},
        ]}],
        "generation_settings": {"seed": 12},
    })
    rows = generate_dataset(spec, seed=12)
    output = tmp_path / ("destination.sql" if helper == "sql-export" else "destination.json")
    control = tmp_path / ("control" + output.suffix)

    def publish(path: Path, **options: Any) -> None:
        if helper == "csv-profile":
            write_csv_profile_artifact(csv, output_path=path, **options)
        elif helper == "folder-profile":
            profile_example_artifacts(
                source, output_path=path, cache_dir=tmp_path / "unused-cache",
                use_cache=False, **options,
            )
        else:
            write_postgres_sql(spec, rows, path, **options)

    publish(control)
    output.write_bytes(b"independent fictional previous artifact\n")
    previous = output.stat()
    options = {} if permission == "omitted" else {"overwrite": permission == "replace"}
    if permission == "refuse":
        with pytest.raises(ValueError, match="unsafe filesystem path"):
            publish(output, **options)
        assert output.read_bytes() == b"independent fictional previous artifact\n"
        installed = output.stat()
        assert (installed.st_dev, installed.st_ino) == (previous.st_dev, previous.st_ino)
    else:
        publish(output, **options)
        assert output.read_bytes() == control.read_bytes()
    assert csv.read_bytes() == before
    assert set(tmp_path.iterdir()) == {source, output, control}
