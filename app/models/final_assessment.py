from pydantic import BaseModel, Field


class FinalAssessment(BaseModel):
    """
    Complete result of a CDSCO medical-device
    software assessment.
    """

    assessment_id: str

    product_name: str

    software_classification: str

    software_classification_rule_id: str | None = None

    risk_classification: str

    risk_rule_id: str | None = None

    status: str

    decision_method: str

    reason: str

    regulatory_evidence: list[dict] = Field(
        default_factory=list
    )

    llm_reasoning: str = ""

    decision_trace: dict