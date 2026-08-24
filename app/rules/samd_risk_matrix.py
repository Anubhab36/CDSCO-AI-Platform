from app.models.assessment import AssessmentRequest


# CDSCO Guidance Section 7.1, Table 2.
#
# Healthcare situation × Significance of information
#
#                    Treat/Diagnose   Drive Management   Inform
# Critical                 D                 C              B
# Serious                  C                 B              A
# Non-Serious              B                 A              A

RISK_MATRIX = {
    "Critical": {
        "Treat or Diagnose": "D",
        "Drive Clinical Management": "C",
        "Inform": "B",
    },
    "Serious": {
        "Treat or Diagnose": "C",
        "Drive Clinical Management": "B",
        "Inform": "A",
    },
    "Non-Serious": {
        "Treat or Diagnose": "B",
        "Drive Clinical Management": "A",
        "Inform": "A",
    },
}


def normalize_healthcare_situation(
    value: str
) -> str:
    """
    Normalize the healthcare-situation value into
    the canonical CDSCO matrix terminology.
    """

    value = value.strip().lower()

    mapping = {
        "critical": "Critical",
        "serious": "Serious",
        "non-serious": "Non-Serious",
        "non serious": "Non-Serious",
    }

    return mapping.get(value, "")


def normalize_significance(
    value: str
) -> str:
    """
    Normalize the significance-of-information value
    into the canonical CDSCO matrix terminology.
    """

    value = value.strip().lower()

    mapping = {
        "treat or diagnose": "Treat or Diagnose",
        "drive clinical management": (
            "Drive Clinical Management"
        ),
        "inform": "Inform",
        "inform clinical management": "Inform",
    }

    return mapping.get(value, "")


def determine_effective_healthcare_situation(
    assessment: AssessmentRequest,
) -> tuple[str, bool]:
    """
    Determine the effective healthcare situation.

    A non-clinical user in a serious situation without
    specialist support is treated as a critical situation
    for the deterministic classification pathway.

    Returns:
        (effective_situation, escalated)
    """

    situation = normalize_healthcare_situation(
        assessment.healthcare_situation or ""
    )

    user = (
        assessment.target_user or ""
    ).strip().lower()

    if (
        situation == "Serious"
        and "non-clinical" in user
    ):
        return "Critical", True

    return situation, False


def classify_samd_risk(
    assessment: AssessmentRequest,
) -> dict:
    """
    Deterministically classify standalone medical
    device software using the CDSCO risk matrix.

    This function performs no semantic inference.
    Inputs must already represent the regulatory
    parameters.
    """

    effective_situation, escalated = (
        determine_effective_healthcare_situation(
            assessment
        )
    )

    significance = normalize_significance(
        assessment.significance_of_information or ""
    )

    if not effective_situation:
        return {
            "status": "REQUIRES_REVIEW",
            "risk_classification": "UNKNOWN",
            "rule_id": "MDR-SW-005",
            "source": "SRC-MDSW-2026",
            "reason": (
                "Healthcare situation could not be "
                "mapped to the CDSCO classification matrix."
            ),
            "decision_method": "HUMAN_REVIEW",
            "effective_healthcare_situation": None,
            "significance_of_information": significance,
            "escalated_healthcare_situation": False,
        }

    if not significance:
        return {
            "status": "REQUIRES_REVIEW",
            "risk_classification": "UNKNOWN",
            "rule_id": "MDR-SW-005",
            "source": "SRC-MDSW-2026",
            "reason": (
                "Significance of information could not "
                "be mapped to the CDSCO classification matrix."
            ),
            "decision_method": "HUMAN_REVIEW",
            "effective_healthcare_situation": (
                effective_situation
            ),
            "significance_of_information": None,
            "escalated_healthcare_situation": escalated,
        }

    risk_class = RISK_MATRIX[
        effective_situation
    ][significance]

    reason = (
        "Risk class determined using the CDSCO "
        "SaMD risk matrix based on healthcare "
        "situation and significance of information."
    )

    if escalated:
        reason += (
            " Healthcare situation was escalated "
            "from Serious to Critical because the "
            "intended user is non-clinical."
        )

    return {
        "status": "DETERMINED",
        "risk_classification": risk_class,
        "rule_id": "MDR-SW-SAMD-MATRIX-001",
        "source": "SRC-MDSW-2026",
        "provenance": {
            "source_document_id": "CDSCO-MDSW-2026",
            "source_id": "SRC-MDSW-2026",
            "source_type": "GUIDANCE",
            "source_title": (
                "Guidance Document on Medical Device "
                "Software under MDR-2017"
            ),
            "provision": "Section 7.1, Table 2"
        },
        "reason": reason,
        "decision_method": "SAMD_RISK_MATRIX",
        "effective_healthcare_situation": (
            effective_situation
        ),
        "original_healthcare_situation": (
            normalize_healthcare_situation(
                assessment.healthcare_situation or ""
            )
        ),
        "significance_of_information": significance,
        "escalated_healthcare_situation": escalated,
    }
