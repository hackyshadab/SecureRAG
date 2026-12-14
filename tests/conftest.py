from pathlib import Path
from types import SimpleNamespace
import pytest

from services.metadata_store import MetadataStore
from security.security_logger import SecurityLogger
from security.access_control import AccessController


@pytest.fixture
def workspace_id():
    return "workspace_1234567890"


@pytest.fixture
def store(tmp_path):
    return MetadataStore(tmp_path / "metadata.sqlite3")


@pytest.fixture
def logger(store, tmp_path):
    return SecurityLogger(store, tmp_path / "logs")


@pytest.fixture
def access(store, logger):
    return AccessController(store, logger)


def make_settings(tmp_path, **overrides):
    values = {
        "data_dir": tmp_path / "data",
        "documents_dir": tmp_path / "data" / "documents",
        "chroma_dir": tmp_path / "data" / "chroma_db",
        "logs_dir": tmp_path / "data" / "logs",
        "metadata_db_path": tmp_path / "data" / "metadata.sqlite3",
        "max_file_mb": 2,
        "max_pdf_pages": 30,
        "chunk_size": 120,
        "chunk_overlap": 20,
        "retrieval_top_k": 3,
        "retrieval_distance_threshold": 1.55,
        "sensitive_policy": "redact",
        "prompt_sensitivity": "medium",
    }
    values.update(overrides)
    return SimpleNamespace(**values)
