from pathlib import Path

import pymupdf
import pytesseract
from PIL import Image


def extract_page_text(page) -> tuple[str, str]:
    """
    Extract text from a PDF page.

    Uses normal PDF text extraction first.
    If no usable text is found, OCR is used.

    Returns:
        (text, extraction_method)
    """

    text = page.get_text("text").strip()

    if text:
        return text, "text"

    # Render the page as an image for OCR.
    pixmap = page.get_pixmap(
        matrix=pymupdf.Matrix(2, 2),
        alpha=False
    )

    image = Image.frombytes(
        "RGB",
        [
            pixmap.width,
            pixmap.height
        ],
        pixmap.samples
    )

    ocr_text = pytesseract.image_to_string(
        image
    ).strip()

    return ocr_text, "ocr"


def extract_pdf_pages(
    pdf_path: Path
) -> list[dict]:
    """
    Extract page-level text while preserving
    provenance and extraction method.
    """

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF not found: {pdf_path}"
        )

    pages = []

    document = pymupdf.open(
        pdf_path
    )

    try:

        for page_number, page in enumerate(
            document,
            start=1
        ):

            text, extraction_method = (
                extract_page_text(page)
            )

            pages.append(
                {
                    "page_number": page_number,
                    "text": text,
                    "extraction_method": (
                        extraction_method
                    )
                }
            )

    finally:
        document.close()

    return pages


def extract_pdf_document(
    pdf_path: Path,
    document_id: str
) -> dict:
    """
    Extract a complete PDF while retaining
    document-level and page-level provenance.
    """

    pages = extract_pdf_pages(
        pdf_path
    )

    return {
        "document_id": document_id,
        "filename": pdf_path.name,
        "page_count": len(pages),
        "pages": pages
    }