"""Small helpers shared by UI and services."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path


def format_timestamp(value: str | None) -> str:
    if not value:
        return "—"
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.astimezone().strftime("%d %b %Y · %H:%M")
    except ValueError:
        return value


def human_size(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / (1024 * 1024):.1f} MB"


def ensure_data_directories(data_dir: Path) -> None:
    for child in ("documents", "chroma_db", "logs"):
        (data_dir / child).mkdir(parents=True, exist_ok=True)
