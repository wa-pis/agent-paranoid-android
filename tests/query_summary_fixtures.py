"""Build fictional SQL column metadata and batched aggregate responses."""
import re
from collections.abc import Sequence


def batch_aggregate_rows(sql: str, summaries: Sequence[dict[str, object]]) -> list[dict[str, object]]:
    aliases = re.findall(r'AS "(__apa_(\d+)_([a-z_]+))"', sql)
    if not aliases:
        raise AssertionError("expected a batched aggregate query")
    return [{alias: summaries[int(index)][name] for alias, index, name in aliases
             if name in summaries[int(index)]}]


def column_metadata(
    name: str, data_type: str, nullable: bool | str, **extra: object,
) -> dict[str, object]:
    """Return fresh ordered metadata with explicit adapter-native literals."""
    return {"column_name": name, "data_type": data_type, "is_nullable": nullable, **extra}
