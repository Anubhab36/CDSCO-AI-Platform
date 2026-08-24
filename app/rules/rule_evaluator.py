import json
from pathlib import Path

from app.models.assessment import AssessmentRequest


RULE_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "rules"
    / "classification_rules.json"
)


def load_classification_rules() -> dict:
    """
    Load active classification rules from the
    versioned regulatory rule registry.
    """

    with open(
        RULE_FILE,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def normalize_software_relationship(
    assessment: AssessmentRequest
) -> str:
    """
    Convert the assessment's software-role description
    into a normalized relationship value.

    This is intentionally conservative.
    Ambiguous descriptions return UNKNOWN rather
    than forcing a classification pathway.
    """

    role = (
        assessment.software_role or ""
    ).strip().lower()

    if not role:
        return "unknown"

    device_linked_indicators = [
        "embedded",
        "integrated into",
        "part of medical device",
        "inside medical device",
        "drives device",
        "controls device",
        "influences device"
    ]

    independent_indicators = [
        "standalone",
        "independent software",
        "independent application"
    ]

    if any(
        indicator in role
        for indicator in device_linked_indicators
    ):
        return "drives_device"

    if any(
        indicator in role
        for indicator in independent_indicators
    ):
        return "independent"

    return "unknown"


def _get_provenance(rule: dict) -> dict:
    """
    Return the structured regulatory provenance
    attached to a classification rule.
    """

    return rule.get("provenance", {})


def evaluate_classification_rules(
    assessment: AssessmentRequest
) -> dict:
    """
    Evaluate the assessment against the
    machine-readable classification rules.

    The evaluator does not assign a Class A/B/C/D
    unless a rule explicitly provides a supported
    classification outcome.
    """

    registry = load_classification_rules()

    relationship = (
        normalize_software_relationship(
            assessment
        )
    )

    active_rules = [
        rule
        for rule in registry.get(
            "rules",
            []
        )
        if rule.get("status") == "ACTIVE"
    ]

    # Highest priority rules are evaluated first.
    active_rules.sort(
        key=lambda rule: rule.get(
            "priority",
            0
        ),
        reverse=True
    )

    # ------------------------------------------------
    # Device-linked software
    # ------------------------------------------------

    if relationship == "drives_device":

        for rule in active_rules:

            if rule.get(
                "rule_type"
            ) != "DEVICE_LINKED_SOFTWARE":
                continue

            provenance = _get_provenance(rule)

            return {
                "status": "MATCHED",
                "rule_id": rule.get(
                    "rule_id"
                ),
                "rule_type": rule.get(
                    "rule_type"
                ),
                "classification_method": (
                    rule.get(
                        "outcome",
                        {}
                    ).get(
                        "classification_method"
                    )
                ),
                "risk_classification": "UNKNOWN",
                "requires_associated_device_class": (
                    rule.get(
                        "requires_associated_device_class",
                        False
                    )
                ),
                "source_id": provenance.get(
                    "source_id"
                ),
                "provenance": provenance,
                "reason": (
                    "The software description indicates "
                    "a relationship with a medical device. "
                    "The associated device classification "
                    "is required before determining the "
                    "software risk class."
                )
            }

    # ------------------------------------------------
    # Independent software
    # ------------------------------------------------

    if relationship == "independent":

        for rule in active_rules:

            if rule.get(
                "rule_type"
            ) != "INDEPENDENT_SOFTWARE":
                continue

            provenance = _get_provenance(rule)

            return {
                "status": "MATCHED",
                "rule_id": rule.get(
                    "rule_id"
                ),
                "rule_type": rule.get(
                    "rule_type"
                ),
                "classification_method": (
                    rule.get(
                        "outcome",
                        {}
                    ).get(
                        "classification_method"
                    )
                ),
                "risk_classification": "UNKNOWN",
                "requires_associated_device_class": (
                    rule.get(
                        "requires_associated_device_class",
                        False
                    )
                ),
                "source_id": provenance.get(
                    "source_id"
                ),
                "provenance": provenance,
                "reason": (
                    "The software description indicates "
                    "independent operation. The software "
                    "must therefore be classified in its "
                    "own right using the applicable "
                    "regulatory parameters."
                )
            }

    # ------------------------------------------------
    # Insufficient information
    # ------------------------------------------------

    for rule in active_rules:

        if rule.get(
            "rule_type"
        ) != "REVIEW_REQUIRED":
            continue

        provenance = _get_provenance(rule)

        return {
            "status": "REQUIRES_REVIEW",
            "rule_id": rule.get(
                "rule_id"
            ),
            "rule_type": rule.get(
                "rule_type"
            ),
            "classification_method": (
                rule.get(
                    "outcome",
                    {}
                ).get(
                    "classification_method"
                )
            ),
            "risk_classification": "UNKNOWN",
            "requires_associated_device_class": False,
            "source_id": provenance.get(
                "source_id"
            ),
            "provenance": provenance,
            "reason": (
                "The available software relationship "
                "information is insufficient to determine "
                "the applicable classification pathway."
            )
        }

    return {
        "status": "REQUIRES_REVIEW",
        "rule_id": None,
        "rule_type": None,
        "classification_method": "HUMAN_REVIEW",
        "risk_classification": "UNKNOWN",
        "requires_associated_device_class": False,
        "source_id": None,
        "provenance": {},
        "reason": (
            "No applicable active classification "
            "rule was found."
        )
    }
