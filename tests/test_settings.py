import json
import pytest
from config.settings import AppSettings, save_local_settings, load_settings


def test_settings_validation_and_persistence(tmp_path):
    path = tmp_path / "config" / "local_settings.json"
    save_local_settings({"chunk_size": 1200, "chunk_overlap": 200, "ollama_model": "qwen3:4b", "data_dir": str(tmp_path / "localdata")}, path)
    stored = json.loads(path.read_text())
    assert stored["chunk_size"] == 1200
    assert stored["chunk_overlap"] == 200
    assert stored["ollama_model"] == "qwen3:4b"
    loaded = load_settings(tmp_path)
    assert loaded.chunk_size == 1200
    assert loaded.data_dir == (tmp_path / "localdata").resolve()


def test_invalid_chunk_overlap_is_rejected():
    with pytest.raises(ValueError, match="chunk_overlap"):
        AppSettings(chunk_size=400, chunk_overlap=400).validate()


def test_nonlocal_ollama_url_is_rejected():
    with pytest.raises(ValueError, match="loopback"):
        AppSettings(ollama_base_url="http://192.168.1.10:11434").validate()


def test_custom_sensitive_patterns_validate_and_persist(tmp_path):
    path = tmp_path / "config" / "local_settings.json"
    custom = {"employee_id": r"EMP-[0-9]{6}"}
    save_local_settings({"extra_sensitive_patterns": custom}, path)
    loaded = load_settings(tmp_path)
    assert loaded.extra_sensitive_patterns == custom
    with pytest.raises(ValueError, match="Invalid regex"):
        AppSettings(extra_sensitive_patterns={"bad_pattern": "[broken"}).validate()
