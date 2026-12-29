"""Shared metadata-only result contract for synthetic bundle engines."""

from typing import Any, Literal

from pydantic import BaseModel

from test_data_agent.core.settings import GenerationMode, OutputFormat
from test_data_agent.validation.reconciliation import DatasetValidationReport


class DatasetGenerationResult(BaseModel):
    seed: int
    output_format: OutputFormat
    mode: GenerationMode
    row_counts: dict[str, int]
    validation: DatasetValidationReport
    business_validation: Any | None = None
    synthetic: Literal[True] = True
    source_rows_copied: Literal[False] = False
