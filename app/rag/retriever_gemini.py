import json
import os
from pathlib import Path

import faiss
import numpy as np
from google import genai
from dotenv import load_dotenv

load_dotenv(
    Path(__file__).resolve().parents[2] / ".env"
)

RAG_DIR = Path(__file__).resolve().parent

VECTOR_DIR = RAG_DIR / "vector_store"

INDEX_FILE = VECTOR_DIR / "regulatory.index"

METADATA_FILE = VECTOR_DIR / "metadata.json"

EMBEDDING_MODEL = "gemini-embedding-001"


def create_client():
    """
    Create Gemini client using the
    GEMINI_API_KEY environment variable.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY environment variable "
            "is not configured."
        )

    return genai.Client(api_key=api_key)


def load_vector_store():
    """
    Load FAISS index and chunk metadata.
    """

    if not INDEX_FILE.exists():
        raise FileNotFoundError(
            f"FAISS index not found: {INDEX_FILE}"
        )

    if not METADATA_FILE.exists():
        raise FileNotFoundError(
            f"Metadata file not found: {METADATA_FILE}"
        )

    index = faiss.read_index(
        str(INDEX_FILE)
    )

    with open(
        METADATA_FILE,
        "r",
        encoding="utf-8"
    ) as file:
        metadata = json.load(file)

    return index, metadata


def embed_query(
    client,
    query: str
):
    """
    Convert a user query into an embedding.
    """

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=query
    )

    vector = np.array(
        [
            response.embeddings[0].values
        ],
        dtype="float32"
    )

    faiss.normalize_L2(vector)

    return vector


def retrieve_regulatory_evidence(
    query: str,
    top_k: int = 5
) -> list[dict]:
    """
    Retrieve the most relevant regulatory
    chunks for a query.
    """

    if not query.strip():
        return []

    client = create_client()

    index, metadata = load_vector_store()

    query_vector = embed_query(
        client,
        query
    )

    scores, indices = index.search(
        query_vector,
        top_k
    )

    results = []

    for score, index_position in zip(
        scores[0],
        indices[0]
    ):
        if index_position < 0:
            continue

        if index_position >= len(metadata):
            continue

        chunk = dict(
            metadata[index_position]
        )

        chunk["similarity_score"] = float(
            score
        )

        results.append(chunk)

    return results