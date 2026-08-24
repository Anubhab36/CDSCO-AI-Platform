from datetime import datetime

from pydantic import BaseModel


class AssessmentSummary(BaseModel):
    assessment_id: str
    product_name: str
    software_type: str
    risk_classification: str
    decision_status: str
    decision_method: str
    created_at: datetime


class AssessmentListResponse(BaseModel):
    count: int
    assessments: list[AssessmentSummary]
