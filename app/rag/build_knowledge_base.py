import json
from pathlib import Path

from app.rag.pdf_loader import extract_pdf_document
from app.rag.chunker import chunk_pages


DOCUMENTS_DIR = (
    Path(__file__).resolve().parent
    / "documents"
)

OUTPUT_FILE = (
    Path(__file__).resolve().parent
    / "chunks"
    / "regulatory_chunks.json"
)


DOCUMENT_CONFIG = {
    "MDR_2017.pdf": "CDSCO-MDR-2017",
    "CDSCO_Software_Classification_2021.pdf": "CDSCO-SW-2021",
    "CDSCO_Medical_Device_Software_Guidance_2026.pdf":
        "CDSCO-MDSW-2026"
}


def build_knowledge_base():
    """
    Extract and chunk all configured CDSCO documents.
    """

    all_chunks = []

    for filename, document_id in (
        DOCUMENT_CONFIG.items()
    ):

        pdf_path = (
            DOCUMENTS_DIR / filename
        )

        if not pdf_path.exists():
            raise FileNotFoundError(
                f"Missing document: {pdf_path}"
            )

        print(
            f"Processing: {filename}"
        )

        document = extract_pdf_document(
            pdf_path,
            document_id
        )

        chunks = chunk_pages(
            document["pages"],
            document["document_id"]
        )

        all_chunks.extend(chunks)

        print(
            f"  Pages: {document['page_count']}"
        )

        print(
            f"  Chunks: {len(chunks)}"
        )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            all_chunks,
            file,
            indent=2,
            ensure_ascii=False
        )

    print()
    print(
        f"Total chunks: {len(all_chunks)}"
    )

    print(
        f"Saved to: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    build_knowledge_base()