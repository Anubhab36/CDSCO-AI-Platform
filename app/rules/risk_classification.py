import json
from pathlib import Path

from app.models.assessment import AssessmentRequest
from app.rules.published_classification import (
    find_published_classification
)
from app.rules.rule_evaluator import (
    evaluate_classification_rules
)
from app.rules.parameter_validation import (
    validate_classification_parameters
)
from app.rules.samd_risk_matrix import (
    classify_samd_risk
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

            "provenance": published_result.get(
                "provenance",
                {}
            ),

            "match_type": published_result.get(
                "match_type",
                "NONE"
            ),

            "match_confidence": published_result.get(
                "match_confidence",
                0.0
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
            "match_type": "NONE",
            "match_confidence": 0.0,
            "reason": (
                "Software type must be determined "
                "before risk classification."
            ),
            "decision_method": (
                "INSUFFICIENT_INFORMATION"
            )
        }

    # ---------------------------------------------
    # STEP 3: Validate regulatory parameters
    # ---------------------------------------------

    parameter_result = (
        validate_classification_parameters(
            assessment
        )
    )

    if not parameter_result["can_classify"]:

        return {
            "status": "REQUIRES_REVIEW",
            "risk_classification": "UNKNOWN",
            "rule_id": "MDR-SW-005",
            "source": "SRC-MDSW-2026",
            "provenance": {},
            "match_type": "NONE",
            "match_confidence": 0.0,
            "missing_parameters": (
                parameter_result[
                    "missing_parameters"
                ]
            ),
            "reason": (
                "Required regulatory classification "
                "parameters are missing: "
                + ", ".join(
                    parameter_result[
                        "missing_parameters"
                    ]
                )
            ),
            "decision_method": (
                "INSUFFICIENT_INFORMATION"
            )
        }

    # ---------------------------------------------
    # STEP 4: Evaluate machine-readable rules
    # ---------------------------------------------

    rule_result = (
        evaluate_classification_rules(
            assessment
        )
    )

    # ---------------------------------------------
    # STEP 5: Apply SiMD associated-device class
    # ---------------------------------------------

    if software_type == "SiMD":

        associated_class = (
            assessment.associated_device_class
        )

        if associated_class in {
            "A",
            "B",
            "C",
            "D"
        }:

            return {
                "status": "DETERMINED",
                "risk_classification": (
                    associated_class
                ),
                "rule_id": (
                    "MDR-SW-DEVICE-LINKED"
                ),
                "source": "SRC-MDR-2017",
                "provenance": {
                    "source_document_id": (
                        "CDSCO-MDR-2017"
                    ),
                    "source_id": "SRC-MDR-2017",
                    "source_type": "REGULATION",
                    "source_title": (
                        "Medical Devices Rules, 2017"
                    ),
                    "provision": (
                        "First Schedule, Part I, "
                        "Basic Principles"
                    )
                },
                "match_type": "NONE",
                "match_confidence": 1.0,
                "reason": (
                    "The software is linked to a "
                    "medical device and therefore "
                    "inherits the associated device "
                    "risk classification."
                ),
                "decision_method": (
                    "ASSOCIATED_DEVICE_CLASS"
                ),
                "associated_device_class": (
                    associated_class
                )
            }

    # ---------------------------------------------
    # STEP 6: Apply deterministic SaMD risk matrix
    # ---------------------------------------------

    if software_type == "SaMD":

        matrix_result = classify_samd_risk(
            assessment
        )

        if matrix_result["status"] == "DETERMINED":

            return {
                **matrix_result,
                "match_type": "NONE",
                "match_confidence": 1.0,
                "provenance": {
                    "source_document_id": (
                        "CDSCO-MDSW-2026"
                    ),
                    "source_id": "SRC-MDSW-2026",
                    "source_type": "GUIDANCE",
                    "source_title": (
                        "Guidance Document on Medical "
                        "Device Software under MDR-2017"
                    ),
                    "provision": (
                        "Section 7.1, Table 2"
                    )
                }
            }

    # ---------------------------------------------
    # STEP 7: Convert evaluator result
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

            "provenance": rule_result.get(
                "provenance",
                {}
            ),

            "match_type": "NONE",
            "match_confidence": 0.0,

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
    # STEP 8: Human review fallback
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

        "match_type": "NONE",
        "match_confidence": 0.0,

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