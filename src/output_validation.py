
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCHEMA_PATH = ROOT / "config/output_schema_v1.json"

SCHEMA_VERSION = "1.0"


def load_schema():
    return json.loads(
        SCHEMA_PATH.read_text(encoding="utf-8")
    )


def validate_output(raw_text):

    if not isinstance(raw_text, str):
        raise ValueError("Output must be a string")

    try:
        result = json.loads(raw_text)

    except json.JSONDecodeError:
        raise ValueError("Invalid JSON output") from None

    schema = load_schema()

    if not isinstance(result, dict):
        raise ValueError("Output must be a JSON object")

    if set(result) != set(schema["required"]):
        raise ValueError("Missing or unexpected fields")

    if (
        not isinstance(result["answer"], str)
        or not result["answer"].strip()
    ):
        raise ValueError("Invalid answer")

    if result["status"] not in (
        schema["properties"]["status"]["enum"]
    ):
        raise ValueError("Invalid status")

    refs = result["source_refs"]

    if not isinstance(refs, list):
        raise ValueError("Source references must be a list")

    if any(
        not isinstance(ref, str) or not ref.strip()
        for ref in refs
    ):
        raise ValueError("Invalid source reference")

    if type(result["needs_review"]) is not bool:
        raise ValueError("needs_review must be boolean")

    # Conditional requirements
    if result["status"] == "ANSWERED" and not refs:
        raise ValueError("Answered output requires a source")

    expected_review = result["status"] in [
        "REVIEW",
        "INSUFFICIENT_EVIDENCE"
    ]

    if result["needs_review"] != expected_review:
        raise ValueError("Inconsistent review status")

    return result


def safe_review():
    return {
        "answer": (
            "The response could not be validated. "
            "Please request clarification or review."
        ),
        "status": "REVIEW",
        "source_refs": [],
        "needs_review": True
    }
