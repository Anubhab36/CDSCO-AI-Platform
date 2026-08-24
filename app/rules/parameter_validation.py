from app.models.assessment import AssessmentRequest


REQUIRED_PARAMETERS = (
    "intended_medical_purpose",
    "healthcare_situation",
    "significance_of_information",
    "target_user",
)


def validate_classification_parameters(
    assessment: AssessmentRequest,
) -> dict:
    """
    Determine whether the assessment contains the
    minimum information required for standalone
    software risk classification.

    This validator does not assign a risk class.
    It only determines whether sufficient information
    exists to proceed to a classification rule.
    """

    missing_parameters = []

    if not assessment.intended_medical_purpose.strip():
        missing_parameters.append(
            "intended_medical_purpose"
        )

    for parameter in (
        "healthcare_situation",
        "significance_of_information",
        "target_user",
    ):
        value = getattr(
            assessment,
            parameter,
            None
        )

        if value in (None, "", "UNKNOWN"):
            missing_parameters.append(
                parameter
            )

    if missing_parameters:
        return {
            "status": "INSUFFICIENT_INFORMATION",
            "can_classify": False,
            "missing_parameters": missing_parameters,
        }

    return {
        "status": "SUFFICIENT_INFORMATION",
        "can_classify": True,
        "missing_parameters": [],
    }
