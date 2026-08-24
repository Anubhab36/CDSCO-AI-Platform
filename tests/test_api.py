import uuid

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base
from app.models.final_assessment import FinalAssessment
import app.api.routes as routes


TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={
        "check_same_thread": False
    },
    poolclass=StaticPool
)

TestSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)

Base.metadata.create_all(
    bind=test_engine
)

routes.SessionLocal = TestSessionLocal

client = TestClient(app)


def test_health_endpoint():

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy"
    }


def test_assess_endpoint_returns_completed_assessment(
    monkeypatch
):

    fake_result = FinalAssessment(
        assessment_id=f"test-api-{uuid.uuid4()}",
        product_name="Test Medical Software",
        software_classification="SaMD",
        software_classification_rule_id=(
            "SOFTWARE_TYPE_004"
        ),
        risk_classification="C",
        risk_rule_id=(
            "MDR-SW-SAMD-MATRIX-001"
        ),
        status="DETERMINED",
        decision_method="SAMD_RISK_MATRIX",
        reason="Test deterministic result.",
        regulatory_evidence=[],
        llm_reasoning="Test reasoning.",
        decision_trace={
            "risk_classification": "C"
        }
    )

    monkeypatch.setattr(
        "app.api.routes.run_final_assessment",
        lambda assessment: fake_result
    )

    response = client.post(
        "/api/v1/assess",
        json={
            "product_name": "Test Medical Software",
            "intended_medical_purpose": (
                "Supports medical assessment"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "completed"

    assessment = data["assessment"]

    assert (
        assessment["assessment_id"]
        == fake_result.assessment_id
    )

    assert assessment["software_classification"] == "SaMD"
    assert assessment["risk_classification"] == "C"
    assert assessment["status"] == "DETERMINED"


def test_assess_endpoint_handles_internal_failure(
    monkeypatch
):

    def failing_assessment(assessment):
        raise RuntimeError(
            "Simulated assessment failure"
        )

    monkeypatch.setattr(
        "app.api.routes.run_final_assessment",
        failing_assessment
    )

    response = client.post(
        "/api/v1/assess",
        json={
            "product_name": "Failure Test Software",
            "intended_medical_purpose": (
                "Supports medical assessment"
            )
        }
    )

    assert response.status_code == 500

    data = response.json()

    assert data["status"] == "error"

    assert (
        data["message"]
        == "Assessment processing failed."
    )


def test_get_missing_assessment_returns_404():

    response = client.get(
        "/api/v1/assessments/does-not-exist"
    )

    assert response.status_code == 404

    data = response.json()

    assert data["status"] == "not_found"

    assert (
        data["message"]
        == "Assessment not found."
    )
