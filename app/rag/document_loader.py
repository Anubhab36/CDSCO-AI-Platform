from pathlib import Path


DOCUMENTS_DIR = (
    Path(__file__).resolve().parent
    / "documents"
)


def list_documents() -> list[Path]:
    """
    Return all supported regulatory documents
    stored in the RAG document directory.
    """

    if not DOCUMENTS_DIR.exists():
        return []

    supported_extensions = {
        ".pdf",
        ".txt",
        ".md"
    }

    return [
        path
        for path in DOCUMENTS_DIR.iterdir()
        if (
            path.is_file()
            and path.suffix.lower()
            in supported_extensions
        )
    ]


def load_text_document(
    path: Path
) -> str:
    """
    Load a plain-text or Markdown document.
    """

    if path.suffix.lower() not in {
        ".txt",
        ".md"
    }:
        raise ValueError(
            "This function only supports "
            "TXT and Markdown files."
        )

    return path.read_text(
        encoding="utf-8"
    )


def get_document_metadata(
    path: Path
) -> dict:
    """
    Return basic metadata for a document.
    """

    return {
        "filename": path.name,
        "extension": path.suffix.lower(),
        "size_bytes": path.stat().st_size
    }