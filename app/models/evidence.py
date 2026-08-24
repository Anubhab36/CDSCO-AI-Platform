from pydantic import BaseModel, Field


class RegulatoryEvidence(BaseModel):
    """
    Regulatory evidence retrieved from the
    CDSCO knowledge base.
    """

    document_id: str

    page_number: int

    extraction_method: str

    similarity_score: float = Field(
        ge=0.0,
        le=1.0
    )

    text: str

    # Regulatory provenance
    source_title: str | None = None
    source_type: str | None = None
    provision: str | None = None


class RegulatoryEvidencePackage(BaseModel):
    """
    Structured collection of evidence used
    during a regulatory assessment.
    """

    query: str

    result_count: int

    evidence: list[RegulatoryEvidence]
