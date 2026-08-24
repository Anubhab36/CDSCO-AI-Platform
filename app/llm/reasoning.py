from pathlib import Path
import os

from google import genai

from dotenv import load_dotenv

load_dotenv(
    Path(__file__).resolve().parents[2] / ".env"
)
PRIMARY_MODEL = "gemini-3.7-flash"
FALLBACK_MODEL = "gemini-3.6-flash"

SYSTEM_INSTRUCTION = """
You are a regulatory analysis assistant for an Indian
medical-device software assessment system.

Your role is limited to interpreting and summarizing
the regulatory evidence supplied to you.

You MUST follow these rules:

1. Do not invent regulatory requirements.
2. Do not invent CDSCO classifications.
3. Do not override deterministic rule-engine results.
4. Use only the supplied regulatory evidence.
5. Clearly distinguish evidence from interpretation.
6. If the evidence is insufficient, state that the
   matter requires human regulatory review.
7. Preserve document identifiers and page references
   supplied in the evidence.
8. Do not treat semantic similarity alone as proof
   that a regulatory rule applies.
"""


def create_client():
    """
    Create the Gemini client from GEMINI_API_KEY.
    """

    api_key = os.getenv(
        "GEMINI_API_KEY"
    )

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY environment variable "
            "is not configured."
        )

    return genai.Client(
        api_key=api_key
    )


def build_reasoning_prompt(
    assessment: dict,
    deterministic_result: dict,
    evidence: list[dict]
) -> str:
    """
    Build a constrained reasoning prompt.
    """

    evidence_text = "\n\n".join(
        [
            (
                f"Document: {item.get('document_id')}\n"
                f"Page: {item.get('page_number')}\n"
                f"Similarity: "
                f"{item.get('similarity_score')}\n"
                f"Text:\n{item.get('text')}"
            )
            for item in evidence
        ]
    )

    return f"""
ASSESSMENT

Product:
{assessment.get("product_name")}

Intended medical purpose:
{assessment.get("intended_medical_purpose")}

Software role:
{assessment.get("software_role")}


DETERMINISTIC ENGINE RESULT

{deterministic_result}


RETRIEVED CDSCO EVIDENCE

{evidence_text}


TASK

Provide a structured regulatory interpretation with
the following sections:

1. Assessment Summary
2. Deterministic Result
3. Regulatory Evidence
4. Interpretation
5. Uncertainties
6. Human Review Requirements

The deterministic result is authoritative for the
classification decision.

Do not change, replace, or infer a different
classification from the deterministic result.

If evidence is insufficient, explicitly state that
human regulatory review is required.
"""


def generate_regulatory_reasoning(
    assessment: dict,
    deterministic_result: dict,
    evidence: list[dict]
) -> str:
    """
    Generate a regulatory explanation using Gemini.

    The model receives the deterministic result and
    retrieved regulatory evidence as context.

    The LLM may explain the result but must not
    override the deterministic classification.
    """

    client = create_client()

    prompt = build_reasoning_prompt(
        assessment,
        deterministic_result,
        evidence
    )

    models_to_try = [
        PRIMARY_MODEL,
        FALLBACK_MODEL
    ]

    last_error = None

    for model_name in models_to_try:

        try:

            print(
                f"Trying Gemini model: {model_name}"
            )

            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config={
                    "system_instruction":
                        SYSTEM_INSTRUCTION
                }
            )

            if response.text:
                return response.text

        except Exception as error:

            last_error = error

            print(
                f"Model {model_name} failed: "
                f"{error}"
            )

    raise RuntimeError(
        "All configured Gemini reasoning models "
        "failed."
    ) from last_error
