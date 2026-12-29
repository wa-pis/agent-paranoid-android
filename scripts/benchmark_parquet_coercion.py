"""Bounded fictional probe; startup and row construction precede measurement."""
from __future__ import annotations
import gc
import hashlib
import json
from pathlib import Path
import resource
import sys
import time
import tracemalloc

from typing import Any

def main() -> int:
    import pyarrow as pa
    from test_data_agent.core.field import FieldSpec, FieldType
    from test_data_agent.io import writers

    count = 10000
    fields = [FieldSpec(name="id", data_type=FieldType.INTEGER),
              FieldSpec(name="measure", data_type=FieldType.FLOAT),
              FieldSpec(name="active", data_type=FieldType.BOOLEAN),
              FieldSpec(name="label", data_type=FieldType.STRING),
              FieldSpec(name="day", data_type=FieldType.DATE),
              FieldSpec(name="at", data_type=FieldType.DATETIME),
              FieldSpec.model_validate({"name":"amount","data_type":"decimal",
                  "semantic_type":"numeric_measure","distribution":{"kind":"decimal_range",
                  "precision":4,"scale":2,"min":"0.00","max":"99.99"}}),
              FieldSpec(name="optional", data_type=FieldType.INTEGER, nullable=True)]
    rows: list[dict[str, Any]] = [{"id":i+1,"measure":float(i%23)+0.125,"active":bool(i%2),
             "label":f"synthetic_{i%97}","day":"2024-01-02",
             "at":"2024-01-02T03:04:05+03:00","amount":f"{i%100}.{i%100:02d}",
             "optional":None if i%3==0 else i} for i in range(count)]
    def row_hash() -> str:
        return hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    def arrow_hash(table: Any) -> tuple[str, int]:
        sink = pa.BufferOutputStream()
        with pa.ipc.new_stream(sink,table.schema) as stream:
            stream.write_table(table)
        payload = sink.getvalue().to_pybytes()
        return hashlib.sha256(payload).hexdigest(),len(payload)
    initial = row_hash()
    gc.collect()
    start = time.perf_counter()
    table = writers.typed_parquet_table(rows,fields,pa)
    elapsed = time.perf_counter()-start
    fingerprint,size = arrow_hash(table)
    schema = str(table.schema)
    del table
    gc.collect()
    tracemalloc.start()
    before = tracemalloc.get_traced_memory()[0]
    tracemalloc.reset_peak()
    traced = writers.typed_parquet_table(rows,fields,pa)
    current,peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert arrow_hash(traced)==(fingerprint,size) and row_hash()==initial
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps({"module_sha256":hashlib.sha256(Path(writers.__file__).read_bytes()).hexdigest(),
        "rows":count,"fields":len(fields),"elapsed_seconds":elapsed,
        "python_traced_peak_delta_bytes":peak-before,"python_traced_retained_delta_bytes":current-before,
        "lifetime_process_max_rss_bytes":rss if sys.platform=="darwin" else rss*1024,
        "arrow_ipc_sha256":fingerprint,"arrow_ipc_bytes":size,"schema":schema,
        "input_sha256":initial,"input_unchanged":True,"pyarrow_version":pa.__version__,
        "python_version":sys.version.split()[0]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
