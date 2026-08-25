def build_reasoning_prompt(
    assessment: dict,
    deterministic_result: dict,
    evidence: list[dict]
) -> str:
    """
    Build a constrained regulatory interpretation prompt.

    This function is retained for compatibility and future
    local-LLM use. The production explanation path below
    does not invoke an LLM.
    """

    evidence_text = "\n\n".join(
        [
            (
                f"Document: {item.get('document_id')}\n"
                f"Page: {item.get('page_number')}\n"
                f"Similarity: {item.get('similarity_score')}\n"
                f"Text:\n{item.get('text', '')[:1200]}"
            )
            for item in evidence[:3]
        ]
    )

    return f"""
REGULATORY ASSESSMENT

Product:
{assessment.get("product_name")}

Intended medical purpose:
{assessment.get("intended_medical_purpose")}

Software role:
{assessment.get("software_role")}

DETERMINISTIC RESULT:
{deterministic_result}

REGULATORY EVIDENCE:
{evidence_text}
"""


def _format_evidence(evidence: list[dict]) -> str:
    """
    Format retrieved evidence without treating similarity
    as proof of regulatory applicability.
    """

    if not evidence:
        return (
            "No regulatory evidence was retrieved. "
            "Human regulatory review is required."
        )

    sections = []

    for index, item in enumerate(evidence[:3], 1):

        document_id = item.get(
            "document_id",
            "Unknown document"
        )

        page = item.get(
            "page_number",
            "Unknown"
        )

        text = (
            item.get("text", "")
            .strip()
        )

        sections.append(
            f"{index}. {document_id}, page {page}\n"
            f"   {text}"
        )

    return "\n\n".join(sections)


def generate_regulatory_reasoning(
    assessment: dict,
    deterministic_result: dict,
    evidence: list[dict]
) -> str:
    """
    Generate a fast, deterministic regulatory explanation.

    The rule engine remains authoritative.
    Retrieved evidence is presented as supporting evidence only.

    No local LLM is invoked in this production path.
    """

    product_name = assessment.get(
        "product_name",
        "Not specified"
    )

    medical_purpose = assessment.get(
        "intended_medical_purpose",
        "Not specified"
    )

    software_role = assessment.get(
        "software_role"
    ) or "Not specified"

    status = deterministic_result.get(
        "status",
        "UNKNOWN"
    )

    risk_classification = deterministic_result.get(
        "risk_classification",
        "UNKNOWN"
    )

    rule_id = deterministic_result.get(
        "rule_id"
    ) or "Not specified"

    decision_method = deterministic_result.get(
        "decision_method",
        "Not specified"
    )

    reason = deterministic_result.get(
        "reason",
        "No deterministic reason was supplied."
    )

    source = deterministic_result.get(
        "source"
    ) or "Not specified"

    evidence_text = _format_evidence(
        evidence
    )

    if status == "REQUIRES_REVIEW":

        review_statement = (
            "Human regulatory review is required because "
            "the deterministic engine did not produce a "
            "final classification."
        )

    elif status == "DETERMINED":

        review_statement = (
            "The deterministic engine produced a "
            "determined classification. This explanation "
            "does not independently determine whether any "
            "additional regulatory review is required."
        )

    else:

        review_statement = (
            "The deterministic status is not recognized "
            "as a final determination. Human regulatory "
            "review is required."
        )

    return f"""1. Assessment Summary

Product: {product_name}

Intended medical purpose: {medical_purpose}

Software role: {software_role}


2. Deterministic Result

Status: {status}

Risk classification: {risk_classification}

Rule ID: {rule_id}

Decision method: {decision_method}

Deterministic reason: {reason}

Source: {source}


3. Regulatory Evidence

{evidence_text}


4. Interpretation

The risk classification and decision status reported above
are taken directly from the deterministic rule engine.

The retrieved CDSCO material is provided as supporting
regulatory evidence. Retrieval similarity alone is not
treated as proof that a particular regulatory provision
applies to the assessment.

No classification has been inferred or changed from the
deterministic result.


5. Uncertainties

The explanation is limited to the information supplied by
the assessment, deterministic engine, and retrieved
regulatory evidence.

Additional regulatory facts not present in those sources
have not been inferred.


6. Human Review Requirements

{review_statement}
"""
