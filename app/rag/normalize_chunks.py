import json
import re
from pathlib import Path


INPUT_FILE = (
    Path(__file__).resolve().parent
    / "chunks"
    / "regulatory_chunks.json"
)

OUTPUT_FILE = (
    Path(__file__).resolve().parent
    / "chunks"
    / "normalized_chunks.json"
)


def normalize_text(text: str) -> str:
    """
    Normalize extracted PDF text while preserving
    the original wording and meaning.
    """

    if not text:
        return ""

    # Normalize different line endings.
    text = text.replace(
        "\r\n",
        "\n"
    ).replace(
        "\r",
        "\n"
    )

    # Replace repeated spaces/tabs.
    text = re.sub(
        r"[ \t]+",
        " ",
        text
    )

    # Reduce excessive blank lines.
    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text
    )

    # Remove whitespace surrounding line breaks.
    text = re.sub(
        r" *\n *",
        "\n",
        text
    )

    return text.strip()


def normalize_chunks():
    """
    Load generated chunks, normalize their text,
    and save the cleaned knowledge base.
    """

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}"
        )

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:
        chunks = json.load(file)

    normalized_chunks = []

    for chunk in chunks:

        normalized = dict(chunk)

        normalized["text"] = normalize_text(
            chunk.get("text", "")
        )

        if normalized["text"]:
            normalized_chunks.append(
                normalized
            )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            normalized_chunks,
            file,
            indent=2,
            ensure_ascii=False
        )

    print(
        f"Original chunks: {len(chunks)}"
    )

    print(
        f"Normalized chunks: "
        f"{len(normalized_chunks)}"
    )

    print(
        f"Saved to: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    normalize_chunks()