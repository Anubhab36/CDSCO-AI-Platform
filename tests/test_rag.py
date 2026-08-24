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
from app.rag.evidence import build_regulatory_evidence


def test_regulatory_evidence_contains_required_metadata():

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

    query = (
        f"Medical device software classification. "
        f"Product: {assessment.product_name}. "
        f"Intended medical purpose: "
        f"{assessment.intended_medical_purpose}. "
        f"Software role: {assessment.software_role}."
    )

    package = build_regulatory_evidence(
        query,
        top_k=5
    )

    assert package.result_count > 0
    assert len(package.evidence) > 0

    for evidence in package.evidence:
        assert evidence.document_id
        assert evidence.page_number >= 1
        assert 0.0 <= evidence.similarity_score <= 1.0
        assert evidence.extraction_method
        assert evidence.text.strip()


def test_regulatory_evidence_is_ranked():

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

    query = (
        "Medical device software classification "
        "AI ECG diagnosis"
    )

    package = build_regulatory_evidence(
        query,
        top_k=5
    )

    scores = [
        evidence.similarity_score
        for evidence in package.evidence
    ]

    assert scores == sorted(
        scores,
        reverse=True
    )
