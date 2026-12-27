"""Local JSON Schema capture and review-only spec publication."""

from __future__ import annotations

import errno
import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from test_data_agent.adapters._json_schema import _import_json_schema
from test_data_agent.adapters._json_schema_decode import JsonSchemaImportError
from test_data_agent.core.limits import (
    GenerationBudget,
    GenerationLimitError,
    max_input_file_bytes,
    max_total_input_bytes,
)
from test_data_agent.io.artifacts import write_dataset_spec_artifact
from test_data_agent.io.commands import ensure_file_output_available
from test_data_agent.io.path_policy import PathIdentity, open_regular_file, path_identity
from test_data_agent.io.workflows import ensure_paths_distinct


_ERROR_MESSAGES = {
    "input_not_found": "JSON Schema input was not found",
    "invalid_path": "JSON Schema input/output paths are unavailable or unsafe",
    "invalid_input": "JSON Schema import refused: invalid, unsupported or over-budget input",
    "io_failure": "JSON Schema file operation could not be completed",
    "cancelled": "JSON Schema import was cancelled",
    "internal_error": "JSON Schema import could not be completed",
}


class JsonSchemaFileImportError(ValueError):
    """Fixed safe workflow failure, without transport dependencies or raw input."""

    def __init__(self, code: str) -> None:
        self.code = code if type(code) is str and code in _ERROR_MESSAGES else "internal_error"
        super().__init__(_ERROR_MESSAGES[self.code])


@dataclass(frozen=True)
class JsonSchemaFileImportResult:
    field_count: int
    row_count: int
    assumptions: tuple[str, ...]
    entity_count: int = 1
    review_required: bool = True

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def import_json_schema_file(
    input_path: Path,
    output_path: Path,
    *,
    entity_name: str,
    row_count: int,
    seed: int,
    budget: GenerationBudget | None = None,
) -> JsonSchemaFileImportResult:
    """Capture once and save a candidate; never generate rows or replace files."""
    failure = "invalid_input"
    phase = "paths"
    try:
        invocation_budget = GenerationBudget() if budget is None else budget
        if not isinstance(invocation_budget, GenerationBudget):
            raise JsonSchemaFileImportError("invalid_input")
        invocation_budget.check("JSON Schema file admission")
        if (
            not isinstance(input_path, Path) or not isinstance(output_path, Path)
            or input_path == Path("-") or output_path == Path("-")
            or output_path.suffix.lower() != ".json"
            or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", str(input_path))
            or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", str(output_path))
        ):
            raise JsonSchemaFileImportError("invalid_path")
        input_path, output_path = input_path.expanduser(), output_path.expanduser()
        ensure_paths_distinct(input_path, output_path)
        invocation_budget.check("JSON Schema file admission")
        phase = "capture"
        limit = min(262144, max_input_file_bytes(), max_total_input_bytes())
        payload = _capture_schema(input_path, limit, invocation_budget)
        phase = "mapping"
        candidate = _import_json_schema(
            payload, entity_name=entity_name, row_count=row_count, seed=seed,
            budget=invocation_budget,
        )
        # Prepare the value-free result before any final artifact exists.
        result = JsonSchemaFileImportResult(candidate.field_count, row_count, candidate.assumptions)
        phase = "publication"
        invocation_budget.check("JSON Schema destination admission")
        ensure_file_output_available(output_path, overwrite=False)
        invocation_budget.check("JSON Schema destination admission")
        write_dataset_spec_artifact(
            candidate.spec, output_path, budget=invocation_budget, overwrite=False,
        )
        return result
    except JsonSchemaFileImportError:
        raise
    except (GenerationLimitError, JsonSchemaImportError):
        failure = "invalid_input"
    except FileNotFoundError:
        failure = "input_not_found" if phase == "capture" else "invalid_path"
    except (FileExistsError, PermissionError, IsADirectoryError, NotADirectoryError):
        failure = "invalid_path"
    except ValueError as error:
        # Secure path helpers wrap OSError raised inside their context as well.
        cause = error.__cause__
        if isinstance(cause, FileNotFoundError):
            failure = "input_not_found" if phase == "capture" else "invalid_path"
        elif isinstance(cause, (FileExistsError, PermissionError, IsADirectoryError, NotADirectoryError)) or (
            isinstance(cause, OSError) and cause.errno in {
            errno.ELOOP, errno.ENOTDIR, errno.EISDIR, errno.EACCES,
            errno.EPERM, errno.EEXIST, errno.ENAMETOOLONG,
            }
        ):
            failure = "invalid_path"
        elif isinstance(cause, OSError):
            failure = "io_failure"
        else:
            failure = "invalid_input" if phase == "mapping" else "invalid_path"
    except OSError:
        failure = "io_failure"
    except KeyboardInterrupt:
        failure = "cancelled"
    except RuntimeError as error:
        # Python 3.11 Path.resolve raises RuntimeError from an ELOOP context.
        context = error.__context__
        failure = "invalid_path" if (
            phase == "paths" and isinstance(context, OSError) and context.errno == errno.ELOOP
        ) else "internal_error"
    except Exception:
        failure = "internal_error"
    # Do not keep input-bearing OSError/parser/model errors in __context__.
    raise JsonSchemaFileImportError(failure)


def _capture_schema(path: Path, limit: int, budget: GenerationBudget) -> bytes:
    budget.check("JSON Schema capture")
    with open_regular_file(path) as handle:
        budget.check("JSON Schema capture")
        before = os.fstat(handle.fileno())
        if before.st_size > limit:
            raise JsonSchemaFileImportError("invalid_input")
        chunks: list[bytes] = []
        size = 0
        while True:
            budget.check("JSON Schema capture")
            chunk = handle.read(min(4096, limit - size + 1))
            budget.check("JSON Schema capture")
            if not chunk:
                break
            size += len(chunk)
            if size > limit:
                raise JsonSchemaFileImportError("invalid_input")
            chunks.append(chunk)
        after = os.fstat(handle.fileno())
        if (
            _capture_version(before) != _capture_version(after) or size != after.st_size
            or path_identity(path) != PathIdentity(before.st_dev, before.st_ino, before.st_mode)
        ):
            raise JsonSchemaFileImportError("invalid_input")
        budget.check("JSON Schema capture")
    payload = b"".join(chunks)
    budget.check("JSON Schema capture")
    return payload


def _capture_version(value: os.stat_result) -> tuple[int, int, int, int, int, int]:
    return (value.st_dev, value.st_ino, value.st_mode,
            value.st_size, value.st_mtime_ns, value.st_ctime_ns)
