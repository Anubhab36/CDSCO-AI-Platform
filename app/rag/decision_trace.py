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

    provenance = risk_result.get(
        "provenance",
        {}
    )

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

        source_document_id=provenance.get(
            "source_document_id"
        ),

        source_title=provenance.get(
            "source_title"
        ),

        source_type=provenance.get(
            "source_type"
        ),

        source_provision=provenance.get(
            "provision"
        ),

        source_page=provenance.get(
            "source_page"
        ),

        match_type=risk_result.get(
            "match_type",
            "NONE"
        ),

        match_confidence=risk_result.get(
            "match_confidence",
            0.0
        ),

        evidence=evidence_package.evidence
    )
