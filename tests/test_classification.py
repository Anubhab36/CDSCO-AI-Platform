from app.models.assessment import AssessmentRequest
from app.rules.classification import determine_software_type


def test_standalone_software_is_samd():

    assessment = AssessmentRequest(
        product_name="AI ECG Analysis System",
        intended_medical_purpose="Analyzes ECG data",
        software_role="Standalone software performing medical analysis"
    )

    result = determine_software_type(assessment)

    assert result["classification"] == "SaMD"
    assert result["status"] == "DETERMINED"


def test_embedded_software_is_simd():

    assessment = AssessmentRequest(
        product_name="Patient Monitor Software",
        intended_medical_purpose="Monitors patient vital signs",
        software_role=(
            "Embedded software integrated "
            "into medical device hardware"
        )
    )

    result = determine_software_type(assessment)

    assert result["classification"] == "SiMD"
    assert result["status"] == "DETERMINED"


def test_insufficient_information_requires_review():

    assessment = AssessmentRequest(
        product_name="Unknown Medical Software",
        intended_medical_purpose="Medical application"
    )

    result = determine_software_type(assessment)

    assert result["classification"] == "UNKNOWN"
    assert result["status"] == "REQUIRES_REVIEW"