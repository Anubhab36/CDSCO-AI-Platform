from app.models.assessment import AssessmentRequest


def determine_software_type(
    assessment: AssessmentRequest
) -> dict:
    """
    Determines the initial software classification pathway.

    This function is intentionally deterministic.
    It does not use an LLM or probabilistic reasoning.
    """

    software_type = assessment.software_type_indicator

    # Explicitly provided classification
    if software_type == "SaMD":
        return {
            "status": "DETERMINED",
            "classification": "SaMD",
            "rule_id": "SOFTWARE_TYPE_001",
            "reason": (
                "The assessment input explicitly identifies "
                "the software as SaMD."
            )
        }

    if software_type == "SiMD":
        return {
            "status": "DETERMINED",
            "classification": "SiMD",
            "rule_id": "SOFTWARE_TYPE_002",
            "reason": (
                "The assessment input explicitly identifies "
                "the software as SiMD."
            )
        }

    # Attempt to infer pathway from the software role.
    if assessment.software_role:

        role = assessment.software_role.lower()

        embedded_indicators = [
            "embedded",
            "integrated into",
            "part of medical device",
            "inside medical device",
            "device hardware"
        ]

        independent_indicators = [
            "standalone",
            "independent software",
            "independent application"
        ]

        if any(
            indicator in role
            for indicator in embedded_indicators
        ):
            return {
                "status": "DETERMINED",
                "classification": "SiMD",
                "rule_id": "SOFTWARE_TYPE_003",
                "reason": (
                    "The software description indicates "
                    "integration with a medical device."
                )
            }

        if any(
            indicator in role
            for indicator in independent_indicators
        ):
            return {
                "status": "DETERMINED",
                "classification": "SaMD",
                "rule_id": "SOFTWARE_TYPE_004",
                "reason": (
                    "The software description indicates "
                    "independent operation."
                )
            }

    # Insufficient evidence
    return {
        "status": "REQUIRES_REVIEW",
        "classification": "UNKNOWN",
        "rule_id": "SOFTWARE_TYPE_005",
        "reason": (
            "Available information is insufficient to "
            "determine the software classification pathway."
        )
    }