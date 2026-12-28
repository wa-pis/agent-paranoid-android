"""Bounded local DDL capture and review-only candidate publication."""

from __future__ import annotations

import errno
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from test_data_agent.adapters._postgres_ddl import import_postgres_ddl
from test_data_agent.adapters._postgres_ddl_parse import DdlImportError
from test_data_agent.core.limits import (
    GenerationBudget, GenerationLimitError, max_input_file_bytes, max_total_input_bytes,
)
from test_data_agent.io._json_schema_import import _capture_schema, JsonSchemaFileImportError
from test_data_agent.io.artifacts import write_dataset_spec_artifact
from test_data_agent.io.commands import ensure_file_output_available
from test_data_agent.io.workflows import ensure_paths_distinct


_MESSAGES = {
    "input_not_found": "PostgreSQL DDL input was not found",
    "invalid_path": "PostgreSQL DDL input/output paths are unavailable or unsafe",
    "invalid_input": "PostgreSQL DDL import refused: invalid or over-budget input",
    "io_failure": "PostgreSQL DDL file operation could not be completed",
    "cancelled": "PostgreSQL DDL import was cancelled",
    "internal_error": "PostgreSQL DDL import could not be completed",
}


class DdlFileImportError(ValueError):
    """Fixed safe workflow failure, including when debug presentation is selected."""

    def __init__(self, code: str, reason: str | None = None) -> None:
        self.code = code if type(code) is str and code in _MESSAGES else "internal_error"
        safe_reason = DdlImportError(reason).code if reason is not None else None
        message = (f"PostgreSQL DDL import refused: {safe_reason}"
                   if self.code == "invalid_input" and safe_reason is not None else _MESSAGES[self.code])
        super().__init__(message)


@dataclass(frozen=True)
class DdlFileImportResult:
    entity_count: int
    field_count: int
    rows_per_entity: int
    assumptions: tuple[str, ...]
    review_required: bool = True

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def import_postgres_ddl_file(
    input_path: Path, output_path: Path, *, row_count: int, seed: int,
    budget: GenerationBudget | None = None,
) -> DdlFileImportResult:
    """Capture once and save a candidate; never generate rows or replace files."""
    failure, phase = "invalid_input", "paths"
    reason: str | None = None
    try:
        invocation_budget = GenerationBudget() if budget is None else budget
        if not isinstance(invocation_budget, GenerationBudget):
            raise DdlFileImportError("invalid_input")
        invocation_budget.check("DDL file admission")
        if (
            not isinstance(input_path, Path) or not isinstance(output_path, Path)
            or input_path == Path("-") or output_path == Path("-")
            or output_path.suffix.lower() != ".json"
            or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", str(input_path))
            or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", str(output_path))
        ):
            raise DdlFileImportError("invalid_path")
        input_path, output_path = input_path.expanduser(), output_path.expanduser()
        ensure_paths_distinct(input_path, output_path)
        invocation_budget.check("DDL file admission")
        phase = "capture"
        # Reuse the metadata importer regular-file identity/stability owner.
        payload = _capture_schema(input_path, min(65536, max_input_file_bytes(), max_total_input_bytes()), invocation_budget)
        phase = "mapping"
        candidate = import_postgres_ddl(payload, row_count=row_count, seed=seed, budget=invocation_budget)
        result = DdlFileImportResult(len(candidate.spec.entities), candidate.field_count,
                                     row_count, candidate.assumptions)
        phase = "publication"
        invocation_budget.check("DDL destination admission")
        ensure_file_output_available(output_path, overwrite=False)
        invocation_budget.check("DDL destination admission")
        write_dataset_spec_artifact(candidate.spec, output_path, budget=invocation_budget, overwrite=False)
        return result
    except DdlFileImportError:
        raise
    except DdlImportError as error:
        reason = error.code
    except (GenerationLimitError, JsonSchemaFileImportError):
        pass
    except FileNotFoundError:
        failure = "input_not_found" if phase == "capture" else "invalid_path"
    except (FileExistsError, PermissionError, IsADirectoryError, NotADirectoryError):
        failure = "invalid_path"
    except ValueError as error:
        cause = error.__cause__
        if isinstance(cause, FileNotFoundError):
            failure = "input_not_found" if phase == "capture" else "invalid_path"
        elif isinstance(cause, OSError):
            failure = "invalid_path" if cause.errno in {
                errno.ELOOP, errno.ENOTDIR, errno.EISDIR, errno.EACCES,
                errno.EPERM, errno.EEXIST, errno.ENAMETOOLONG,
            } else "io_failure"
        else:
            failure = "invalid_input" if phase == "mapping" else "invalid_path"
    except OSError:
        failure = "io_failure"
    except KeyboardInterrupt:
        failure = "cancelled"
    except RuntimeError as error:
        failure = "invalid_path" if (
            phase == "paths" and isinstance(error.__context__, OSError)
            and error.__context__.errno == errno.ELOOP
        ) else "internal_error"
    except Exception:
        failure = "internal_error"
    raise DdlFileImportError(failure, reason)
