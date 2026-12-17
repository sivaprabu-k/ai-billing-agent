def chunk_text(
    extracted_pages: list[dict],
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> list[dict]:
    """
    Split extracted document content into overlapping chunks.
    Preserve page numbers and metadata.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be non-negative and smaller than chunk_size"
        )

    chunks = []
    chunk_index = 0

    step = chunk_size - chunk_overlap

    for page in extracted_pages:
        content = page["content"].strip()

        if not content:
            continue

        start = 0

        while start < len(content):
            end = start + chunk_size
            chunk_content = content[start:end].strip()

            if chunk_content:
                chunks.append({
                    "content": chunk_content,
                    "chunk_index": chunk_index,
                    "page_number": page["page_number"],
                    "metadata": page.get("metadata", {}),
                })

                chunk_index += 1

            start += step

    return chunks
