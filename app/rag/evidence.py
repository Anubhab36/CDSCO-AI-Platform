from app.models.evidence import (
    RegulatoryEvidence,
    RegulatoryEvidencePackage
)

from app.rag.retriever import (
    retrieve_regulatory_evidence
)


def build_regulatory_evidence(
    query: str,
    top_k: int = 5
) -> RegulatoryEvidencePackage:
    """
    Retrieve regulatory material and convert it
    into a validated evidence package.
    """

    results = retrieve_regulatory_evidence(
        query,
        top_k=top_k
    )

    evidence_items = []

    for result in results:

        evidence_items.append(
            RegulatoryEvidence(
                document_id=result[
                    "document_id"
                ],

                page_number=result[
                    "page_number"
                ],

                extraction_method=result[
                    "extraction_method"
                ],

                similarity_score=result[
                    "similarity_score"
                ],

                text=result[
                    "text"
                ]
            )
        )

    return RegulatoryEvidencePackage(
        query=query,
        result_count=len(
            evidence_items
        ),
        evidence=evidence_items
    )