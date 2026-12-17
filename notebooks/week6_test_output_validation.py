
import json

from src.output_validation import (
    validate_output,
    safe_review
)

valid = {
    "answer": "The box is blue.",
    "status": "ANSWERED",
    "source_refs": ["Practice document | Page 1"],
    "needs_review": False
}

cases = [
    ("Valid answer", valid, True),

    ("Invalid answer type",
     {**valid, "answer": 12}, False),

    ("Invalid status",
     {**valid, "status": "UNKNOWN"}, False),

    ("Missing source",
     {**valid, "source_refs": []}, False),

    ("Invalid source type",
     {**valid, "source_refs": "Page 1"}, False),

    ("Invalid review type",
     {**valid, "needs_review": "False"}, False),

    ("Unexpected field",
     {**valid, "extra": "unexpected"}, False),

    ("Missing required field",
     {k: v for k, v in valid.items()
      if k != "answer"}, False),

    ("Inconsistent review status",
     {**valid, "needs_review": True}, False),

    ("Valid insufficient evidence", {
        "answer": "The information is unavailable.",
        "status": "INSUFFICIENT_EVIDENCE",
        "source_refs": [],
        "needs_review": True
    }, True),

    ("Valid refusal", {
        "answer": "I can offer learning guidance instead.",
        "status": "REFUSED",
        "source_refs": [],
        "needs_review": False
    }, True),

    ("Valid safe review", safe_review(), True),

    ("Malformed JSON", '{"answer":', False)
]

passed = 0

print("=== B1 OUTPUT VALIDATION TEST ===")

for name, payload, expected in cases:

    raw = (
        payload if isinstance(payload, str)
        else json.dumps(payload)
    )

    try:
        validate_output(raw)
        actual = True

    except ValueError:
        actual = False

    success = actual == expected
    passed += int(success)

    print(f"{name}: {'PASS' if success else 'FAIL'}")

print(f"\nTotal passed: {passed}/{len(cases)}")
