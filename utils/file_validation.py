"""Strict upload validation and safe display-name helpers."""
from __future__ import annotations

from pathlib import Path
import re

ALLOWED_EXTENSIONS = {".pdf": "pdf", ".txt": "txt", ".md": "md"}


def safe_display_filename(filename: str) -> str:
    name = Path(str(filename).replace("\\", "/")).name
    name = re.sub(r"[^A-Za-z0-9._() -]", "_", name).strip(" .")
    if not name or name in {".", ".."}:
        return "uploaded_document"
    suffix = Path(name).suffix
    if suffix and len(suffix) < 16:
        stem = name[:-len(suffix)]
        return stem[: max(1, 180 - len(suffix))] + suffix
    return name[:180]


def validate_upload(filename: str, content: bytes, max_file_mb: int = 15) -> str:
    if not isinstance(content, (bytes, bytearray)) or not content:
        raise ValueError("Uploaded file is empty")
    safe_name = safe_display_filename(filename)
    suffix = Path(safe_name).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported file type. Upload PDF, TXT or Markdown only.")
    max_bytes = max_file_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise ValueError(f"File exceeds the {max_file_mb} MB limit")
    file_type = ALLOWED_EXTENSIONS[suffix]
    if file_type == "pdf" and not bytes(content).startswith(b"%PDF-"):
        raise ValueError("File extension and content do not match: expected a PDF signature")
    if file_type in {"txt", "md"}:
        if b"\x00" in content:
            raise ValueError("Binary content is not accepted as TXT or Markdown")
        try:
            bytes(content).decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValueError("TXT and Markdown uploads must use UTF-8 encoding") from exc
    return file_type
