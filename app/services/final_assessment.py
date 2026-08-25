from app.llm.reasoning import (
    generate_regulatory_reasoning
)

from app.models.assessment import (
    AssessmentRequest
)

from app.models.final_assessment import (
    FinalAssessment
)

from app.rag.evidence import (
    build_regulatory_evidence
)

from app.rag.decision_trace import (
    build_decision_trace
)

from app.rules.classification import (
    determine_software_type
)

from app.rules.risk_classification import (
    classify_risk
)

import uuid


def run_final_assessment(
    assessment: AssessmentRequest
) -> FinalAssessment:
    """
    Execute the complete CDSCO assessment pipeline.

    Deterministic rules remain authoritative for
    classification. RAG supplies regulatory evidence.
    Gemini provides interpretation and explanation.
    """

    assessment_id = str(
        uuid.uuid4()
    )

    # -----------------------------------------
    # 1. Software classification
    # -----------------------------------------

    software_result = (
        determine_software_type(
            assessment
        )
    )

    software_classification = (
        software_result.get(
            "classification",
            "UNKNOWN"
        )
    )

    # -----------------------------------------
    # 2. Risk classification
    # -----------------------------------------

    risk_result = classify_risk(
        assessment,
        software_classification
    )

    # -----------------------------------------
    # 3. Build regulatory query
    # -----------------------------------------

    rag_query = (
    f"Medical device software classification and "
    f"risk classification under CDSCO. "
    f"Standalone MDSW SaMD risk classification, "
    f"Table 2, significance of information, "
    f"healthcare situation, intended purpose, "
    f"First Schedule of MDR-2017. "
    f"Product: {assessment.product_name}. "
    f"Intended medical purpose: "
    f"{assessment.intended_medical_purpose}. "
    f"Software role: "
    f"{assessment.software_role or 'Not specified'}."
)
    # -----------------------------------------
    # 4. Retrieve CDSCO evidence
    # -----------------------------------------

    evidence_package = (
        build_regulatory_evidence(
            rag_query,
            top_k=5
        )
    )

    # -----------------------------------------
    # 5. Generate LLM explanation
    # -----------------------------------------

    llm_reasoning = (
        generate_regulatory_reasoning(
            assessment.model_dump(),
            risk_result,
            evidence_package.model_dump()[
                "evidence"
            ]
        )
    )

    # -----------------------------------------
    # 6. Build decision trace
    # -----------------------------------------

    decision_trace = build_decision_trace(
        assessment_id=assessment_id,
        software_type_result=software_result,
        risk_result=risk_result,
        evidence_package=evidence_package
    )

    # -----------------------------------------
    # 7. Return final structured assessment
    # -----------------------------------------

    return FinalAssessment(
        assessment_id=assessment_id,

        product_name=assessment.product_name,

        software_classification=(
            software_classification
        ),

        software_classification_rule_id=(
            software_result.get(
                "rule_id"
            )
        ),

        risk_classification=(
            risk_result.get(
                "risk_classification",
                "UNKNOWN"
            )
        ),

        risk_rule_id=(
            risk_result.get(
                "rule_id"
            )
        ),

        status=(
            risk_result.get(
                "status",
                "REQUIRES_REVIEW"
            )
        ),

        decision_method=(
            risk_result.get(
                "decision_method",
                "HUMAN_REVIEW"
            )
        ),

        reason=(
            risk_result.get(
                "reason",
                ""
            )
        ),

        regulatory_evidence=(
            evidence_package.model_dump()[
                "evidence"
            ]
        ),

        llm_reasoning=llm_reasoning,

        decision_trace=(
            decision_trace.model_dump()
        )
    )