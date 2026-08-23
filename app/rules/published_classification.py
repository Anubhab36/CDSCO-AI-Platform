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


def find_published_classification(
    assessment: AssessmentRequest
) -> dict:
    """
    Attempt to match the product against a published
    CDSCO software classification entry.

    This is an exact-name prototype matcher.
    Production matching will later use normalized
    terminology and controlled semantic matching.
    """

    registry = load_published_classifications()

    product_name = (
        assessment.product_name
        .strip()
        .lower()
    )

    for entry in registry.get(
        "classifications",
        []
    ):

        if entry.get("status") != "ACTIVE":
            continue

        entry_name = (
            entry.get("name", "")
            .strip()
            .lower()
        )

        if product_name == entry_name:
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
                    "source"
                )
            }

    return {
        "status": "NO_MATCH",
        "risk_classification": "UNKNOWN",
        "rule_id": None,
        "matched_name": None,
        "source": None
    }