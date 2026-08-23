from app.models.decision_trace import DecisionTrace
from app.models.evidence import RegulatoryEvidencePackage


def build_decision_trace(
    assessment_id: str,
    software_type_result: dict,
    risk_result: dict,
    evidence_package: RegulatoryEvidencePackage
) -> DecisionTrace:
    """
    Combine deterministic classification results
    and regulatory RAG evidence into an auditable
    decision trace.
    """

    return DecisionTrace(
        assessment_id=assessment_id,

        software_type=software_type_result.get(
            "classification",
            "UNKNOWN"
        ),

        software_type_rule_id=software_type_result.get(
            "rule_id"
        ),

        risk_classification=risk_result.get(
            "risk_classification",
            "UNKNOWN"
        ),

        risk_rule_id=risk_result.get(
            "rule_id"
        ),

        decision_method=risk_result.get(
            "decision_method",
            "HUMAN_REVIEW"
        ),

        status=risk_result.get(
            "status",
            "REQUIRES_REVIEW"
        ),

        reason=risk_result.get(
            "reason",
            ""
        ),

        evidence=evidence_package.evidence
    )