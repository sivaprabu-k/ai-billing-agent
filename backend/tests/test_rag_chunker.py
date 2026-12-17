import pytest
from app.rag.chunker import chunk_text


def test_chunk_text_size_and_overlap():
    content = "A" * 2500

    extracted_pages = [
        {
            "content": content,
            "page_number": 1,
            "metadata": {"file_type": "pdf"},
        }
    ]

    chunks = chunk_text(extracted_pages)

    assert len(chunks) == 4

    assert len(chunks[0]["content"]) == 1000
    assert len(chunks[1]["content"]) == 1000
    assert len(chunks[2]["content"]) == 900
    assert len(chunks[3]["content"]) == 100

    assert chunks[0]["content"][800:] == chunks[1]["content"][:200]


def test_chunk_text_preserves_page_numbers():
    extracted_pages = [
        {
            "content": "Page one content",
            "page_number": 1,
            "metadata": {"file_type": "pdf"},
        },
        {
            "content": "Page two content",
            "page_number": 2,
            "metadata": {"file_type": "pdf"},
        },
    ]

    chunks = chunk_text(extracted_pages)

    assert chunks[0]["page_number"] == 1
    assert chunks[1]["page_number"] == 2
    assert chunks[0]["chunk_index"] == 0
    assert chunks[1]["chunk_index"] == 1


def test_chunk_text_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_text(
            [{"content": "Sample text", "page_number": 1}],
            chunk_size=100,
            chunk_overlap=100,
        )
