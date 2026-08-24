from datetime import datetime

from pydantic import BaseModel


class AssessmentDetailResponse(BaseModel):
    assessment_id: str
    product_name: str
    intended_medical_purpose: str
    software_type: str
    risk_classification: str
    decision_status: str
    decision_method: str
    decision_reason: str
    decision_trace: dict
    created_at: datetime
