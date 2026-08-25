import json
import os
from pathlib import Path

import faiss
from google import genai


CHUNKS_FILE = (
    Path(__file__).resolve().parent
    / "chunks"
    / "normalized_chunks.json"
)

VECTOR_DIR = (
    Path(__file__).resolve().parent
    / "vector_store"
)

INDEX_FILE = (
    VECTOR_DIR / "regulatory.index"
)

METADATA_FILE = (
    VECTOR_DIR / "metadata.json"
)


EMBEDDING_MODEL = (
    "gemini-embedding-001"
)


def load_chunks() -> list[dict]:
    """
    Load normalized regulatory chunks.
    """

    if not CHUNKS_FILE.exists():
        raise FileNotFoundError(
            f"Chunks file not found: {CHUNKS_FILE}"
        )

    with open(
        CHUNKS_FILE,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def create_client():
    """
    Create Gemini API client using the
    GEMINI_API_KEY environment variable.
    """

    api_key = os.getenv(
        "GEMINI_API_KEY"
    )

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY environment variable "
            "is not configured."
        )

    return genai.Client(
        api_key=api_key
    )


def generate_embeddings(
    client,
    texts: list[str]
):
    """
    Generate Gemini embeddings for a list
    of regulatory text chunks.
    """

    embeddings = []

    for index, text in enumerate(texts):

        print(
            f"Embedding "
            f"{index + 1}/{len(texts)}"
        )

        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=text
        )

        embeddings.append(
            response.embeddings[0].values
        )

    return embeddings


def build_vector_store():

    chunks = load_chunks()

    if not chunks:
        raise ValueError(
            "No regulatory chunks available."
        )

    client = create_client()

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    embeddings = generate_embeddings(
        client,
        texts
    )

    import numpy as np

    embedding_matrix = np.array(
        embeddings,
        dtype="float32"
    )

    # Normalize vectors so inner-product
    # search behaves as cosine similarity.
    faiss.normalize_L2(
        embedding_matrix
    )

    dimension = (
        embedding_matrix.shape[1]
    )

    index = faiss.IndexFlatIP(
        dimension
    )

    index.add(
        embedding_matrix
    )

    VECTOR_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    faiss.write_index(
        index,
        str(INDEX_FILE)
    )

    with open(
        METADATA_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            chunks,
            file,
            indent=2,
            ensure_ascii=False
        )

    print()
    print(
        f"Embedding dimension: {dimension}"
    )

    print(
        f"Vectors stored: "
        f"{index.ntotal}"
    )

    print(
        f"Index saved to: "
        f"{INDEX_FILE}"
    )

    print(
        f"Metadata saved to: "
        f"{METADATA_FILE}"
    )


if __name__ == "__main__":
    build_vector_store()