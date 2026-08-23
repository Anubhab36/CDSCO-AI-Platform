from app.models.assessment import AssessmentRequest
from app.rules.risk_classification import classify_risk


def test_published_cdsco_classification_match():

    assessment = AssessmentRequest(
        product_name="Ventilator software",
        intended_medical_purpose=(
            "Controls and supports ventilator operation"
        )
    )

    result = classify_risk(
        assessment,
        "SaMD"
    )

    assert result["status"] == "DETERMINED"
    assert result["risk_classification"] == "C"
    assert (
        result["decision_method"]
        == "PUBLISHED_CLASSIFICATION"
    )


def test_unknown_samd_requires_review():

    assessment = AssessmentRequest(
        product_name="AI ECG Analysis System",
        intended_medical_purpose="Analyzes ECG data",
        software_role=(
            "Standalone software performing medical analysis"
        )
    )

    result = classify_risk(
        assessment,
        "SaMD"
    )

    assert result["status"] == "REQUIRES_REVIEW"
    assert result["risk_classification"] == "UNKNOWN"


def test_unknown_simd_requires_review():

    assessment = AssessmentRequest(
        product_name="Patient Monitor Software",
        intended_medical_purpose=(
            "Monitors patient vital signs"
        ),
        software_role=(
            "Embedded software integrated "
            "into medical device hardware"
        )
    )

    result = classify_risk(
        assessment,
        "SiMD"
    )

    assert result["status"] == "REQUIRES_REVIEW"
    assert result["risk_classification"] == "UNKNOWN"