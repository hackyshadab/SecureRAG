import fitz
import pytest

from core.document_loader import load_document
from utils.file_validation import safe_display_filename, validate_upload


def test_accepts_utf8_text_and_markdown():
    assert validate_upload("notes.txt", b"hello", 1) == "txt"
    parsed = load_document("notes.md", b"# Title\n\nA paragraph.")
    assert parsed.file_type == "md"
    assert parsed.pages[0].page_number == 1
    assert "A paragraph" in parsed.text


def test_rejects_unsupported_and_mismatched_files():
    with pytest.raises(ValueError, match="Unsupported"):
        validate_upload("payload.exe", b"MZ")
    with pytest.raises(ValueError, match="signature"):
        validate_upload("fake.pdf", b"not a pdf")
    with pytest.raises(ValueError, match="UTF-8"):
        validate_upload("bad.txt", b"\xff\xfe\xfa")


def test_rejects_empty_oversize_and_binary_text():
    with pytest.raises(ValueError, match="empty"):
        validate_upload("empty.txt", b"")
    with pytest.raises(ValueError, match="limit"):
        validate_upload("big.txt", b"x" * (2 * 1024 * 1024), max_file_mb=1)
    with pytest.raises(ValueError, match="Binary"):
        validate_upload("binary.md", b"a\x00b")


def test_extracts_pdf_and_enforces_page_limit():
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "SecureRAG PDF sample text")
    pdf_bytes = document.tobytes()
    document.close()
    parsed = load_document("sample.pdf", pdf_bytes)
    assert "SecureRAG PDF sample text" in parsed.text
    with pytest.raises(ValueError, match="page limit"):
        load_document("sample.pdf", pdf_bytes, max_pdf_pages=0)


def test_sanitizes_display_filename():
    assert safe_display_filename("../../private/notes.txt") == "notes.txt"
    assert "<" not in safe_display_filename("<script>.txt")
    long_name = safe_display_filename("a" * 220 + ".txt")
    assert len(long_name) <= 180 and long_name.endswith(".txt")
