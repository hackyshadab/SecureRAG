import pytest
from core.llm_client import OllamaClient
from config.settings import validate_local_ollama_url


def test_remote_ollama_endpoint_is_rejected():
    with pytest.raises(ValueError, match="loopback"):
        validate_local_ollama_url("https://example.com")
    with pytest.raises(ValueError):
        OllamaClient("http://user:password@127.0.0.1:11434")


def test_loopback_endpoints_are_accepted():
    assert validate_local_ollama_url("http://127.0.0.1:11434/") == "http://127.0.0.1:11434"
    assert validate_local_ollama_url("http://localhost:11434") == "http://localhost:11434"
