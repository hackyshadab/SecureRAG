"""Character-window chunking with overlap and page provenance."""
from __future__ import annotations

from dataclasses import dataclass
from core.document_loader import PageText


@dataclass(frozen=True)
class TextChunk:
    text: str
    page_number: int
    chunk_index: int


def chunk_pages(pages: list[PageText] | tuple[PageText, ...], chunk_size: int = 900, overlap: int = 120) -> list[TextChunk]:
    if chunk_size < 1 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("chunk_size must be positive and overlap must be in [0, chunk_size)")
    chunks: list[TextChunk] = []
    chunk_index = 0
    step = chunk_size - overlap
    for page in pages:
        text = " ".join(page.text.split())
        if not text:
            continue
        start = 0
        while start < len(text):
            fragment = text[start : start + chunk_size].strip()
            if fragment:
                chunks.append(TextChunk(fragment, page.page_number, chunk_index))
                chunk_index += 1
            if start + chunk_size >= len(text):
                break
            start += step
    return chunks
