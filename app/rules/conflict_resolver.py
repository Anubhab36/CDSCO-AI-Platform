RISK_CLASS_ORDER = {
    "A": 1,
    "B": 2,
    "C": 3,
    "D": 4
}


def resolve_highest_risk(
    classifications: list[str]
) -> str:
    """
    Resolve multiple applicable risk classifications
    by selecting the highest applicable risk class.
    """

    valid_classes = [
        classification
        for classification in classifications
        if classification in RISK_CLASS_ORDER
    ]

    if not valid_classes:
        return "UNKNOWN"

    return max(
        valid_classes,
        key=lambda classification:
            RISK_CLASS_ORDER[classification]
    )