import pytest
from core.document_loader import PageText
from core.text_chunker import chunk_pages


def test_chunks_with_overlap_and_page_provenance():
    page = PageText(7, "abcdefghijklmnopqrstuvwxyz")
    chunks = chunk_pages([page], chunk_size=10, overlap=3)
    assert [chunk.text for chunk in chunks] == ["abcdefghij", "hijklmnopq", "opqrstuvwx", "vwxyz"]
    assert all(chunk.page_number == 7 for chunk in chunks)
    assert [chunk.chunk_index for chunk in chunks] == list(range(4))


def test_chunk_config_validation_and_empty_pages():
    with pytest.raises(ValueError):
        chunk_pages([PageText(1, "hello")], chunk_size=10, overlap=10)
    assert chunk_pages([PageText(1, "  ")], 100, 10) == []
