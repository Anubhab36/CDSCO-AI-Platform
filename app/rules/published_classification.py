import json
from pathlib import Path

from app.models.assessment import AssessmentRequest


REGISTRY_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "rules"
    / "published_software_classifications.json"
)


def load_published_classifications() -> dict:
    """
    Load the published CDSCO software classification registry.
    """

    with open(
        REGISTRY_FILE,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def normalize_product_name(
    value: str
) -> str:
    """
    Normalize harmless formatting differences
    without performing fuzzy semantic matching.
    """

    return " ".join(
        value.strip().lower().split()
    )


def find_published_classification(
    assessment: AssessmentRequest
) -> dict:
    """
    Attempt to match the product against a published
    CDSCO software classification entry.

    Published entries are reference classifications,
    not active machine-readable regulatory rules.

    This is an exact-name prototype matcher.
    Production matching will later use normalized
    terminology and controlled semantic matching.
    """

    registry = load_published_classifications()

    product_name = normalize_product_name(
        assessment.product_name
    )

    for entry in registry.get(
        "classifications",
        []
    ):

        # Published examples are deliberately stored
        # as REFERENCE rather than ACTIVE rules.
        if entry.get("status") != "REFERENCE":
            continue

        entry_name = normalize_product_name(
            entry.get("name", "")
        )

        if product_name == entry_name:

            provenance = {
                "source_document_id": entry.get(
                    "source_document_id"
                ),
                "source_id": entry.get(
                    "source_id"
                ),
                "source_type": entry.get(
                    "source_type"
                ),
                "source_title": (
                    "Classification of Medical Device "
                    "pertaining to Software under the "
                    "provisions of Medical Devices Rules 2017"
                ),
                "classification_type": entry.get(
                    "classification_type"
                )
            }

            return {
                "status": "MATCHED",

                "risk_classification": entry.get(
                    "risk_class"
                ),

                "rule_id": entry.get(
                    "rule_id"
                ),

                "matched_name": entry.get(
                    "name"
                ),

                "source": entry.get(
                    "source_id"
                ),

                "provenance": provenance,
                "match_type": "EXACT_NORMALIZED",
                "match_confidence": 1.0
            }

    return {
        "status": "NO_MATCH",
        "risk_classification": "UNKNOWN",
        "rule_id": None,
        "matched_name": None,
        "source": None,
        "provenance": {},
        "match_type": "NONE",
        "match_confidence": 0.0
    }
