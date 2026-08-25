import json
from pathlib import Path

import faiss
import numpy as np
import requests


RAG_DIR = Path(__file__).resolve().parent

VECTOR_DIR = RAG_DIR / "vector_store_local"

INDEX_FILE = VECTOR_DIR / "regulatory.index"

METADATA_FILE = VECTOR_DIR / "metadata.json"

OLLAMA_URL = "http://localhost:11434/api/embed"

EMBEDDING_MODEL = "all-minilm"


# ---------------------------------------------------------
# Query intent boosts
# ---------------------------------------------------------

QUERY_CONCEPTS = {
    "risk_classification": [
        "risk classification",
        "risk class",
        "classification",
        "table 2",
        "significance of information",
    ],

    "standalone": [
        "standalone",
        "standalone software",
        "standalone mdsw",
    ],

    "drive_influence": [
        "drive",
        "drives",
        "influence",
        "influences",
        "control",
        "adjust",
    ],

    "mdsw_definition": [
        "medical device software",
        "mdsw",
        "medical purpose",
        "intended medical purpose",
    ],

    "basic_classification": [
        "basic principles",
        "classification provisions",
        "intended purpose",
        "first schedule",
    ],
}


CONCEPT_TERMS = {
    "risk_classification": [
        "risk classification",
        "risk class",
        "table 2",
        "significance of information",
        "treatment or diagnosis",
        "drive clinical management",
        "inform clinical management",
    ],

    "standalone": [
        "standalone medical device software",
        "standalone mdsw",
        "standalone software",
        "table 2. risk classification of mdsw which are standalone",
    ],

    "drive_influence": [
        "drives or influences",
        "drive or influence",
        "driving or influencing",
        "control a hardware medical device",
        "same risk class",
    ],

    "mdsw_definition": [
        "medical device software",
        "mdsw",
        "medical purpose",
        "intended medical purpose",
    ],

    "basic_classification": [
        "basic principles for classification",
        "classification provisions",
        "intended purpose",
        "first schedule",
    ],
}

def load_vector_store():
    """
    Load local FAISS index and chunk metadata.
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


def embed_query(query: str):
    """
    Convert a user query into a local embedding
    using Ollama.
    """

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": EMBEDDING_MODEL,
            "input": query
        },
        timeout=120
    )

    if not response.ok:
        print("Ollama error:")
        print(response.text)

    response.raise_for_status()

    data = response.json()

    vector = np.array(
        [data["embeddings"][0]],
        dtype="float32"
    )

    faiss.normalize_L2(vector)

    return vector


def detect_query_concepts(query: str) -> set[str]:
    """
    Detect a small number of regulatory concepts from
    the user's query.

    This is intentionally deterministic and conservative.
    """

    query_lower = query.lower()

    concepts = set()

    for concept, phrases in QUERY_CONCEPTS.items():

        for phrase in phrases:

            if phrase in query_lower:
                concepts.add(concept)
                break

    return concepts


def calculate_concept_boost(
    query_concepts: set[str],
    text: str
) -> float:
    """
    Apply small deterministic boosts when retrieved
    evidence contains terminology directly related to
    the detected regulatory concept.

    Semantic similarity remains the primary signal.
    """

    if not query_concepts:
        return 0.0

    text_lower = text.lower()

    boost = 0.0

    for concept in query_concepts:

        terms = CONCEPT_TERMS.get(
            concept,
            []
        )

        matched_terms = 0

        for term in terms:

            if term in text_lower:
                matched_terms += 1

        if matched_terms:

            # Small boost per concept.
            #
            # This prevents keyword matching from
            # completely overriding semantic similarity.
            boost += min(
                matched_terms * 0.008,
                0.04
            )

    return boost


def rerank_results(
    query: str,
    results: list[dict]
) -> list[dict]:
    """
    Rerank semantic retrieval results using a small,
    deterministic regulatory concept boost.

    FAISS similarity remains the dominant signal.
    """

    query_concepts = detect_query_concepts(
        query
    )

    reranked = []

    for result in results:

        semantic_score = float(
            result.get(
                "similarity_score",
                0.0
            )
        )

        concept_boost = (
            calculate_concept_boost(
                query_concepts,
                result.get(
                    "text",
                    ""
                )
            )
        )

        anchor_boost = min(
            result.get(
                "anchor_matches",
                0
            ) * 0.03,
            0.12
        )

        rerank_score = (
            semantic_score
            + concept_boost
            + anchor_boost
        )

        item = dict(result)

        item["similarity_score"] = semantic_score

        item["rerank_score"] = float(
            rerank_score
        )

        item["concept_boost"] = float(
            concept_boost
        )

        item["anchor_boost"] = float(
            anchor_boost
        )

        reranked.append(item)

    reranked.sort(
        key=lambda item: item[
            "rerank_score"
        ],
        reverse=True
    )

    return reranked

def find_regulatory_anchor_candidates(
    query: str,
    metadata: list[dict],
    limit: int = 10
) -> list[dict]:
    """
    Find highly targeted regulatory chunks using
    terminology actually present in the indexed
    regulatory material.
    """

    query_lower = query.lower()

    anchors = []

    if (
        "risk classification" in query_lower
        or "risk class" in query_lower
        or "classification" in query_lower
        or "samd" in query_lower
    ):
        anchors.extend([
            "risk classification of mdsw",
            "table 2",
            "significance of information",
            "risk class",
        ])

    if "standalone" in query_lower:
        anchors.extend([
            "standalone",
            "table 2. risk classification of mdsw which are standalone",
        ])

    if (
        "drive" in query_lower
        or "influence" in query_lower
    ):
        anchors.extend([
            "drives or influences",
            "drive or influence",
            "same risk class",
        ])

    if not anchors:
        return []

    candidates = []

    for item in metadata:

        text = item.get(
            "text",
            ""
        ).lower()

        matched_anchors = []

        for anchor in anchors:

            if anchor in text:
                matched_anchors.append(
                    anchor
                )

        if matched_anchors:

            candidate = dict(item)

            candidate[
                "anchor_matches"
            ] = len(
                matched_anchors
            )

            candidate[
                "matched_anchors"
            ] = matched_anchors

            candidates.append(
                candidate
            )

    candidates.sort(
        key=lambda item: (
            item.get(
                "anchor_matches",
                0
            ),
            -item.get(
                "page_number",
                9999
            )
        ),
        reverse=True
    )

    return candidates[:limit]

def retrieve_regulatory_evidence(
    query: str,
    top_k: int = 5
) -> list[dict]:
    """
    Retrieve the most relevant regulatory chunks
    using local embeddings and deterministic
    regulatory concept reranking.
    """

    if not query.strip():
        return []

    index, metadata = load_vector_store()

    query_vector = embed_query(
        query
    )

    # Retrieve more candidates than requested.
    #
    # This gives the deterministic reranker enough
    # relevant material to work with.
    candidate_k = min(
        max(top_k * 3, 15),
        len(metadata)
    )

    scores, indices = index.search(
        query_vector,
        candidate_k
    )

    candidates = []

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

        candidates.append(chunk)

    # -------------------------------------------------
    # Add targeted regulatory anchor candidates
    # -------------------------------------------------

    anchor_candidates = (
        find_regulatory_anchor_candidates(
            query,
            metadata,
            limit=10
        )
    )

    # -------------------------------------------------
    # Merge semantic + anchor candidates
    # -------------------------------------------------

    merged = {}

    for item in candidates:

        key = (
            item["document_id"],
            item["page_number"],
            item["chunk_index"]
        )

        merged[key] = item

    for item in anchor_candidates:

        key = (
            item["document_id"],
            item["page_number"],
            item["chunk_index"]
        )

        if key in merged:

            merged[key][
                "anchor_matches"
            ] = item.get(
                "anchor_matches",
                0
            )

            merged[key][
                "matched_anchors"
            ] = item.get(
                "matched_anchors",
                []
            )

        else:

            item["similarity_score"] = 0.50

            merged[key] = item

    candidates = list(
        merged.values()
    )

    # -------------------------------------------------
    # Rerank combined candidates
    # -------------------------------------------------

    reranked = rerank_results(
        query,
        candidates
    )

    return reranked[:top_k]