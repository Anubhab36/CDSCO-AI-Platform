import os

from dotenv import load_dotenv
import pytest

load_dotenv(".env")

pytestmark = pytest.mark.integration

if not os.getenv("GEMINI_API_KEY"):
    pytestmark = [
        pytest.mark.integration,
        pytest.mark.skip(
            reason="GEMINI_API_KEY is not configured"
        ),
    ]

from app.models.assessment import AssessmentRequest
from app.services.final_assessment import run_final_assessment


def test_final_assessment_preserves_deterministic_decision():

    assessment = AssessmentRequest(
        product_name="AI ECG Analysis System",
        intended_medical_purpose=(
            "Diagnoses cardiac abnormalities"
        ),
        software_role=(
            "Standalone software performing medical analysis"
        ),
        healthcare_situation="Serious",
        significance_of_information="Treat or Diagnose",
        target_user="Healthcare Professional"
    )

    result = run_final_assessment(assessment)

    assert result.assessment_id
    assert result.product_name == (
        "AI ECG Analysis System"
    )

    assert result.software_classification == "SaMD"

    assert result.risk_classification == "C"

    assert result.status == "DETERMINED"

    assert result.decision_method == (
        "SAMD_RISK_MATRIX"
    )

    assert result.reason

    assert len(result.regulatory_evidence) > 0

    assert result.llm_reasoning

    assert result.decision_trace

    assert (
        result.decision_trace[
            "risk_classification"
        ]
        == "C"
    )

    assert (
        result.decision_trace[
            "decision_method"
        ]
        == "SAMD_RISK_MATRIX"
    )
