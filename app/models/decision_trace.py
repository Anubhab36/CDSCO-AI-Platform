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

    evidence: list[RegulatoryEvidence] = Field(
        default_factory=list
    )