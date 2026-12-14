"""Typed application settings with JSON and environment-variable overrides."""
from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOCAL_SETTINGS_PATH = PROJECT_ROOT / "config" / "local_settings.json"


@dataclass(frozen=True)
class AppSettings:
    data_dir: Path = PROJECT_ROOT / "data"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen3:4b"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_download_enabled: bool = True
    chunk_size: int = 900
    chunk_overlap: int = 120
    retrieval_top_k: int = 5
    retrieval_distance_threshold: float = 1.55
    max_file_mb: int = 15
    max_pdf_pages: int = 300
    sensitive_policy: str = "redact"  # allow | redact | block
    extra_sensitive_patterns: dict[str, str] = field(default_factory=dict)
    prompt_sensitivity: str = "medium"  # low | medium | high
    request_timeout_seconds: int = 120
    log_level: str = "INFO"

    @property
    def metadata_db_path(self) -> Path:
        return self.data_dir / "metadata.sqlite3"

    @property
    def documents_dir(self) -> Path:
        return self.data_dir / "documents"

    @property
    def chroma_dir(self) -> Path:
        return self.data_dir / "chroma_db"

    @property
    def logs_dir(self) -> Path:
        return self.data_dir / "logs"

    def validate(self) -> "AppSettings":
        if not (200 <= self.chunk_size <= 5000):
            raise ValueError("chunk_size must be between 200 and 5000 characters")
        if not (0 <= self.chunk_overlap < self.chunk_size):
            raise ValueError("chunk_overlap must be non-negative and smaller than chunk_size")
        if not (1 <= self.retrieval_top_k <= 20):
            raise ValueError("retrieval_top_k must be between 1 and 20")
        if not (1 <= self.max_file_mb <= 100):
            raise ValueError("max_file_mb must be between 1 and 100")
        if not (1 <= self.max_pdf_pages <= 1000):
            raise ValueError("max_pdf_pages must be between 1 and 1000")
        if not (0.0 < self.retrieval_distance_threshold <= 2.0):
            raise ValueError("retrieval_distance_threshold must be greater than 0 and at most 2")
        if self.request_timeout_seconds < 1:
            raise ValueError("request_timeout_seconds must be positive")
        if self.sensitive_policy not in {"allow", "redact", "block"}:
            raise ValueError("sensitive_policy must be allow, redact, or block")
        if not isinstance(self.extra_sensitive_patterns, dict):
            raise ValueError("extra_sensitive_patterns must be a JSON object of category-to-regex pairs")
        for name, pattern in self.extra_sensitive_patterns.items():
            if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,39}", name):
                raise ValueError("Custom sensitive pattern names must be 1–40 alphanumeric/underscore characters")
            if not isinstance(pattern, str) or not pattern or len(pattern) > 500:
                raise ValueError("Custom sensitive patterns must be non-empty strings of at most 500 characters")
            try:
                re.compile(pattern)
            except re.error as exc:
                raise ValueError(f"Invalid regex for custom sensitive pattern '{name}': {exc}") from exc
        if self.prompt_sensitivity not in {"low", "medium", "high"}:
            raise ValueError("prompt_sensitivity must be low, medium, or high")
        validate_local_ollama_url(self.ollama_base_url)
        return self


def validate_local_ollama_url(value: str) -> str:
    """Only permit local Ollama endpoints to keep document content on-device."""
    parsed = urlparse(value.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Ollama URL must be an absolute HTTP(S) URL")
    hostname = parsed.hostname.lower()
    allowed = {"localhost", "127.0.0.1", "::1"}
    if hostname not in allowed:
        raise ValueError("SecureRAG only permits a loopback Ollama host (localhost/127.0.0.1/::1)")
    if parsed.username or parsed.password:
        raise ValueError("Do not place credentials in the Ollama URL")
    return value.rstrip("/")


def _coerce_value(field: str, value: Any) -> Any:
    path_fields = {"data_dir"}
    bool_fields = {"embedding_download_enabled"}
    int_fields = {"chunk_size", "chunk_overlap", "retrieval_top_k", "max_file_mb", "max_pdf_pages", "request_timeout_seconds"}
    float_fields = {"retrieval_distance_threshold"}
    if field in path_fields:
        return Path(value).expanduser().resolve()
    if field == "extra_sensitive_patterns":
        if isinstance(value, dict):
            return value
        try:
            parsed = json.loads(str(value))
        except json.JSONDecodeError as exc:
            raise ValueError("extra_sensitive_patterns must be valid JSON") from exc
        if not isinstance(parsed, dict):
            raise ValueError("extra_sensitive_patterns must be a JSON object")
        return parsed
    if field in bool_fields:
        if isinstance(value, bool):
            return value
        return str(value).strip().lower() in {"1", "true", "yes", "on"}
    if field in int_fields:
        return int(value)
    if field in float_fields:
        return float(value)
    return str(value)


def load_settings(project_root: Path | None = None) -> AppSettings:
    """Load defaults, then local JSON overrides, then environment overrides."""
    root = Path(project_root or PROJECT_ROOT).resolve()
    try:
        from dotenv import load_dotenv
        load_dotenv(root / ".env", override=False)
    except ImportError:
        pass
    defaults = asdict(AppSettings())
    defaults["data_dir"] = root / "data"
    local_path = Path(os.getenv("SECURERAG_SETTINGS_FILE", root / "config" / "local_settings.json"))
    if local_path.exists():
        try:
            payload = json.loads(local_path.read_text(encoding="utf-8"))
            if isinstance(payload, dict):
                for key, value in payload.items():
                    if key in defaults:
                        defaults[key] = value
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Unable to read local settings file: {exc}") from exc

    env_names = {
        "data_dir": "SECURERAG_DATA_DIR",
        "ollama_base_url": "OLLAMA_BASE_URL",
        "ollama_model": "OLLAMA_MODEL",
        "embedding_model": "EMBEDDING_MODEL",
        "embedding_download_enabled": "EMBEDDING_DOWNLOAD_ENABLED",
        "chunk_size": "CHUNK_SIZE",
        "chunk_overlap": "CHUNK_OVERLAP",
        "retrieval_top_k": "RETRIEVAL_TOP_K",
        "retrieval_distance_threshold": "RETRIEVAL_DISTANCE_THRESHOLD",
        "max_file_mb": "MAX_FILE_MB",
        "max_pdf_pages": "MAX_PDF_PAGES",
        "sensitive_policy": "SENSITIVE_POLICY",
        "extra_sensitive_patterns": "EXTRA_SENSITIVE_PATTERNS_JSON",
        "prompt_sensitivity": "PROMPT_SENSITIVITY",
        "request_timeout_seconds": "REQUEST_TIMEOUT_SECONDS",
        "log_level": "LOG_LEVEL",
    }
    for key, env_name in env_names.items():
        if env_name in os.environ:
            defaults[key] = os.environ[env_name]

    coerced = {key: _coerce_value(key, value) for key, value in defaults.items()}
    return AppSettings(**coerced).validate()


def save_local_settings(values: dict[str, Any], path: Path | None = None) -> Path:
    """Persist only recognized settings; environment variables still take precedence."""
    destination = Path(path or LOCAL_SETTINGS_PATH)
    destination.parent.mkdir(parents=True, exist_ok=True)
    allowed = set(AppSettings.__dataclass_fields__)
    current: dict[str, Any] = {}
    if destination.exists():
        try:
            parsed = json.loads(destination.read_text(encoding="utf-8"))
            if isinstance(parsed, dict):
                current.update(parsed)
        except json.JSONDecodeError:
            current = {}
    for key, value in values.items():
        if key in allowed:
            current[key] = str(value) if isinstance(value, Path) else value
    # Validate the merged file before writing it.
    defaults = asdict(AppSettings())
    defaults.update(current)
    checked = AppSettings(**{k: _coerce_value(k, v) for k, v in defaults.items()}).validate()
    serializable = asdict(checked)
    serializable["data_dir"] = str(checked.data_dir)
    destination.write_text(json.dumps(serializable, indent=2) + "\n", encoding="utf-8")
    return destination
