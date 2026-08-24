from pydantic import BaseModel, Field

from app.models.evidence import RegulatoryEvidence


class DecisionTrace(BaseModel):
    """
    Complete audit trace for a regulatory assessment.
    """

    assessment_id: str

    software_type: str

    software_type_rule_id: str | None = None

    risk_classification: str

    risk_rule_id: str | None = None

    decision_method: str

    status: str

    reason: str

    # Regulatory provenance
    source_document_id: str | None = None
    source_title: str | None = None
    source_type: str | None = None
    source_provision: str | None = None
    source_page: int | None = None

    match_type: str = "NONE"

    match_confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0
    )

    evidence: list[RegulatoryEvidence] = Field(
        default_factory=list
    )
