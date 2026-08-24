from pydantic import BaseModel

from app.models.final_assessment import FinalAssessment


class AssessmentResponse(BaseModel):
    """
    API response containing the completed
    regulatory assessment.
    """

    status: str

    assessment: FinalAssessment
