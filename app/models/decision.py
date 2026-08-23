from typing import List, Optional
from pydantic import BaseModel, Field


class RuleEvaluation(BaseModel):
    rule_id: str
    result: str
    description: Optional[str] = None
    source: Optional[str] = None


class DecisionTrace(BaseModel):
    assessment_id: str

    software_type: str
    risk_classification: str

    decision_status: str
    decision_method: str

    applied_rules: List[RuleEvaluation] = Field(
        default_factory=list
    )

    reason: str

    requires_human_review: bool = False