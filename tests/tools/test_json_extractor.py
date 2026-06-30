from app.tools.json_extractor import extract_json_payload


def test_json_extractor_strips_think_blocks_and_code_fences():
    raw = """
<think>hidden reasoning</think>
```json
{"summary":"demo","task_type":"bug_fix"}
```
"""

    payload = extract_json_payload(raw)

    assert payload["summary"] == "demo"
    assert payload["task_type"] == "bug_fix"


def test_json_extractor_returns_none_for_invalid_json():
    raw = "not a json payload"

    payload = extract_json_payload(raw)

    assert payload is None
