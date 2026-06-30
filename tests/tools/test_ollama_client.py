from app.tools.ollama_client import OllamaClient, OllamaResult


def test_ollama_client_returns_structured_failure_when_transport_errors():
    def fake_transport(url: str, payload: dict, timeout_seconds: int) -> dict:
        raise RuntimeError("connection failed")

    client = OllamaClient(transport=fake_transport)

    result = client.generate("demo prompt")

    assert isinstance(result, OllamaResult)
    assert result.success is False
    assert result.error_message
