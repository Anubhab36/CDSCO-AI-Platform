import json
from pathlib import Path

import faiss
import numpy as np
import requests


CHUNKS_FILE = (
    Path(__file__).resolve().parent
    / "chunks"
    / "normalized_chunks.json"
)

VECTOR_DIR = (
    Path(__file__).resolve().parent
    / "vector_store_local"
)

INDEX_FILE = VECTOR_DIR / "regulatory.index"

METADATA_FILE = VECTOR_DIR / "metadata.json"

OLLAMA_URL = "http://localhost:11434/api/embed"

EMBEDDING_MODEL = "all-minilm"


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


def generate_embeddings(
    texts: list[str]
):
    """
    Generate local embeddings using Ollama.
    """

    embeddings = []

    for index, text in enumerate(texts):

        print(
            f"Embedding "
            f"{index + 1}/{len(texts)}",
            flush=True
        )

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": EMBEDDING_MODEL,
                "input": text
            },
            timeout=120
        )

        if not response.ok:
            print("Ollama error:")
            print(response.text)

        response.raise_for_status()

        data = response.json()

        embeddings.append(
            data["embeddings"][0]
        )

    return embeddings


def build_vector_store():

    chunks = load_chunks()

    if not chunks:
        raise ValueError(
            "No regulatory chunks available."
        )

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    embeddings = generate_embeddings(
        texts
    )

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
        f"Vectors stored: {index.ntotal}"
    )

    print(
        f"Index saved to: {INDEX_FILE}"
    )

    print(
        f"Metadata saved to: {METADATA_FILE}"
    )


if __name__ == "__main__":
    build_vector_store()
