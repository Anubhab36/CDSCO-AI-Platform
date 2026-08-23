import json
from pathlib import Path

from app.models.assessment import AssessmentRequest
from app.rules.published_classification import (
    find_published_classification
)
from app.rules.rule_evaluator import (
    evaluate_classification_rules
)


RULES_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "rules"
    / "software_rules.json"
)


def load_rules() -> dict:
    """
    Load the configured CDSCO rule set.
    """

    with open(
        RULES_FILE,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def classify_risk(
    assessment: AssessmentRequest,
    software_type: str
) -> dict:
    """
    Determine the applicable risk-classification
    pathway using the following priority:

    1. Published CDSCO classification
    2. Machine-readable regulatory rules
    3. Human review
    """

    # ---------------------------------------------
    # STEP 1: Published CDSCO classification
    # ---------------------------------------------

    published_result = (
        find_published_classification(
            assessment
        )
    )

    if published_result["status"] == "MATCHED":

        return {
            "status": "DETERMINED",

            "risk_classification": (
                published_result[
                    "risk_classification"
                ]
            ),

            "rule_id": (
                published_result[
                    "rule_id"
                ]
            ),

            "source": (
                published_result[
                    "source"
                ]
            ),

            "reason": (
                "The product matched a published "
                "CDSCO software classification entry."
            ),

            "decision_method": (
                "PUBLISHED_CLASSIFICATION"
            )
        }

    # ---------------------------------------------
    # STEP 2: Validate software pathway
    # ---------------------------------------------

    if software_type not in {
        "SaMD",
        "SiMD"
    }:

        return {
            "status": "REQUIRES_REVIEW",
            "risk_classification": "UNKNOWN",
            "rule_id": None,
            "source": None,
            "reason": (
                "Software type must be determined "
                "before risk classification."
            ),
            "decision_method": (
                "INSUFFICIENT_INFORMATION"
            )
        }

    # ---------------------------------------------
    # STEP 3: Evaluate machine-readable rules
    # ---------------------------------------------

    rule_result = (
        evaluate_classification_rules(
            assessment
        )
    )

    # ---------------------------------------------
    # STEP 4: Convert evaluator result
    #         into risk-engine response
    # ---------------------------------------------

    if rule_result["status"] == "MATCHED":

        return {
            "status": "REQUIRES_REVIEW",

            "risk_classification": (
                rule_result[
                    "risk_classification"
                ]
            ),

            "rule_id": (
                rule_result[
                    "rule_id"
                ]
            ),

            "source": (
                rule_result[
                    "source_id"
                ]
            ),

            "reason": (
                rule_result[
                    "reason"
                ]
            ),

            "decision_method": (
                rule_result[
                    "classification_method"
                ]
            )
        }

    # ---------------------------------------------
    # STEP 5: Human review fallback
    # ---------------------------------------------

    return {
        "status": "REQUIRES_REVIEW",

        "risk_classification": (
            rule_result[
                "risk_classification"
            ]
        ),

        "rule_id": (
            rule_result[
                "rule_id"
            ]
        ),

        "source": (
            rule_result[
                "source_id"
            ]
        ),

        "reason": (
            rule_result[
                "reason"
            ]
        ),

        "decision_method": (
            rule_result[
                "classification_method"
            ]
        )
    }