"""Load a saved final-task JSON bundle for archive mode."""

from __future__ import annotations

import json
from pathlib import Path

from app.core.models.full_task_models import FullTaskResult


def load_full_task_result_bundle(json_path: Path) -> tuple[FullTaskResult, dict[str, object]]:
    """Load the saved final-task-report JSON and rebuild FullTaskResult."""
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    result_payload = payload.get("result", payload)
    return FullTaskResult.model_validate(result_payload), payload
