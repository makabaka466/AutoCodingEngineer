"""Thin local Ollama client wrapper."""

import json
from dataclasses import dataclass
from urllib import error, request


@dataclass
class OllamaResult:
    """Result of a local Ollama generate call."""

    success: bool
    output_text: str = ""
    error_message: str | None = None


class OllamaClient:
    """Call a local Ollama server for analysis-only use cases."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "deepseek-r1:8b",
        timeout_seconds: int = 60,
        transport=None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.transport = transport or self._default_transport

    def generate(self, prompt: str) -> OllamaResult:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }
        try:
            response = self.transport(
                f"{self.base_url}/api/generate",
                payload,
                self.timeout_seconds,
            )
            return OllamaResult(success=True, output_text=str(response.get("response", "")))
        except Exception as exc:
            return OllamaResult(success=False, error_message=str(exc))

    def _default_transport(self, url: str, payload: dict, timeout_seconds: int) -> dict:
        data = json.dumps(payload).encode("utf-8")
        req = request.Request(url, data=data, headers={"Content-Type": "application/json"})
        try:
            with request.urlopen(req, timeout=timeout_seconds) as response:
                return json.loads(response.read().decode("utf-8"))
        except error.URLError as exc:
            raise RuntimeError(f"Ollama request failed: {exc}") from exc
