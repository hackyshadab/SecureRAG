"""Safe text extraction for PDF, TXT and Markdown uploads."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from utils.file_validation import validate_upload


@dataclass(frozen=True)
class PageText:
    page_number: int
    text: str


@dataclass(frozen=True)
class ExtractedDocument:
    filename: str
    file_type: str
    pages: tuple[PageText, ...]

    @property
    def text(self) -> str:
        return "\n\n".join(page.text for page in self.pages if page.text.strip())


def _clean_text(text: str) -> str:
    text = text.replace("\x00", " ").replace("\r\n", "\n").replace("\r", "\n")
    lines = [" ".join(line.split()) for line in text.split("\n")]
    return "\n".join(line for line in lines if line)


def load_document(filename: str, content: bytes, max_file_mb: int = 15, max_pdf_pages: int = 300) -> ExtractedDocument:
    """Validate and extract an upload in memory. Original bytes are not persisted."""
    file_type = validate_upload(filename, content, max_file_mb=max_file_mb)
    pages: list[PageText] = []
    if file_type == "pdf":
        try:
            import fitz

            with fitz.open(stream=content, filetype="pdf") as pdf:
                if pdf.is_encrypted:
                    raise ValueError("Encrypted PDFs are not supported")
                if len(pdf) == 0:
                    raise ValueError("The PDF contains no pages")
                if len(pdf) > max_pdf_pages:
                    raise ValueError(f"PDF exceeds the {max_pdf_pages}-page limit")
                for index, page in enumerate(pdf, start=1):
                    pages.append(PageText(index, _clean_text(page.get_text("text"))))
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError("The PDF could not be parsed safely") from exc
    else:
        try:
            decoded = content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValueError("TXT and Markdown files must be valid UTF-8 text") from exc
        pages.append(PageText(1, _clean_text(decoded)))
    if not any(page.text.strip() for page in pages):
        raise ValueError("No extractable text was found in this document")
    return ExtractedDocument(Path(filename).name, file_type, tuple(pages))
