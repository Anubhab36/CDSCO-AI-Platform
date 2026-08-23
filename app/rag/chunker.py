def chunk_text(
    text: str,
    chunk_size: int = 1200,
    overlap: int = 200
) -> list[str]:
    """
    Split text into overlapping chunks.
    """

    if not text:
        return []

    if chunk_size <= 0:
        raise ValueError(
            "chunk_size must be greater than zero."
        )

    if overlap < 0:
        raise ValueError(
            "overlap cannot be negative."
        )

    if overlap >= chunk_size:
        raise ValueError(
            "overlap must be smaller than chunk_size."
        )

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:

        end = min(
            start + chunk_size,
            text_length
        )

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        start = end - overlap

    return chunks


def chunk_pages(
    pages: list[dict],
    document_id: str,
    chunk_size: int = 1200,
    overlap: int = 200
) -> list[dict]:
    """
    Convert page-level extracted text into
    provenance-preserving RAG chunks.
    """

    chunks = []

    for page in pages:

        page_number = page.get(
            "page_number"
        )

        text = page.get(
            "text",
            ""
        ).strip()

        extraction_method = page.get(
            "extraction_method",
            "unknown"
        )

        if not text:
            continue

        page_chunks = chunk_text(
            text,
            chunk_size=chunk_size,
            overlap=overlap
        )

        for chunk_index, chunk in enumerate(
            page_chunks
        ):

            chunks.append(
                {
                    "document_id": document_id,

                    "page_number": page_number,

                    "chunk_index": chunk_index,

                    "extraction_method": (
                        extraction_method
                    ),

                    "text": chunk
                }
            )

    return chunks