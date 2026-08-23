import uuid

from app.models.assessment import AssessmentRequest
from app.rag.evidence import build_regulatory_evidence
from app.rag.decision_trace import build_decision_trace
from app.rules.classification import determine_software_type
from app.rules.risk_classification import classify_risk


def run_integrated_assessment(
    assessment: AssessmentRequest
) -> dict:
    """
    Run deterministic classification and RAG evidence
    retrieval as one integrated assessment pipeline.

    RAG provides supporting regulatory evidence.
    Deterministic rules remain responsible for the
    regulatory classification decision.
    """

    assessment_id = str(
        uuid.uuid4()
    )

    # ---------------------------------------------
    # STEP 1: Determine software type
    # ---------------------------------------------

    software_type_result = (
        determine_software_type(
            assessment
        )
    )

    software_type = software_type_result.get(
        "classification",
        "UNKNOWN"
    )

    # ---------------------------------------------
    # STEP 2: Determine risk pathway
    # ---------------------------------------------

    risk_result = classify_risk(
        assessment,
        software_type
    )

    # ---------------------------------------------
    # STEP 3: Build RAG query
    # ---------------------------------------------

    rag_query = (
        f"Medical device software classification. "
        f"Product: {assessment.product_name}. "
        f"Intended medical purpose: "
        f"{assessment.intended_medical_purpose}. "
        f"Software role: "
        f"{assessment.software_role or 'Not specified'}."
    )

    # ---------------------------------------------
    # STEP 4: Retrieve regulatory evidence
    # ---------------------------------------------

    evidence_package = (
        build_regulatory_evidence(
            rag_query,
            top_k=5
        )
    )

    # ---------------------------------------------
    # STEP 5: Build audit trace
    # ---------------------------------------------

    decision_trace = build_decision_trace(
        assessment_id=assessment_id,
        software_type_result=software_type_result,
        risk_result=risk_result,
        evidence_package=evidence_package
    )

    return {
        "assessment_id": assessment_id,
        "software_type_result": (
            software_type_result
        ),
        "risk_result": risk_result,
        "regulatory_evidence": (
            evidence_package.model_dump()
        ),
        "decision_trace": (
            decision_trace.model_dump()
        )
    }