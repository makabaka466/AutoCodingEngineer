"""Helpers for extracting structured JSON from LLM output."""

import json
import re


def extract_json_payload(raw_output: str) -> dict | None:
    """Extract the first valid JSON object from model output."""
    cleaned = re.sub(r"<think>.*?</think>", "", raw_output, flags=re.DOTALL).strip()
    cleaned = re.sub(r"```json|```", "", cleaned).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    candidate = cleaned[start : end + 1]
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        return None
