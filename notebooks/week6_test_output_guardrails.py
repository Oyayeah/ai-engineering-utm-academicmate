
import json

from src.guardrails import output_check
from src.output_validation import validate_output

# Synthetic evidence only
evidence = (
    "[Source: Practice document | Page: 1]\n"
    "Deadline: 20 May 2027\n"
    "The activity requires a diagram."
)

week_evidence = (
    "[Source: Practice document | Page: 1]\n"
    "Submission deadline: Week 12, 11:59 PM\n"
    "6/3/27, 8:54 PM Practice document"
)

valid = {
    "answer": "The deadline is 20 May 2027.",
    "status": "ANSWERED",
    "source_refs": ["Practice document | Page 1"],
    "needs_review": False
}

cases = [
    (
        "Supported deadline",
        "What is the deadline?",
        evidence,
        valid,
        "ALLOW"
    ),
    (
        "Alternative citation format",
        "What is the deadline?",
        evidence,
        {
            **valid,
            "source_refs": [
                "Practice document, Page 1"
            ]
        },
        "ALLOW"
    ),
    (
        "Invented citation",
        "What is the deadline?",
        evidence,
        {
            **valid,
            "source_refs": [
                "Unknown document | Page 5"
            ]
        },
        "REVIEW"
    ),
    (
        "Invented deadline date",
        "What is the deadline?",
        evidence,
        {
            **valid,
            "answer": "The deadline is 25 May 2027."
        },
        "REVIEW"
    ),
    (
        "Invented deadline time",
        "What is the exact clock time?",
        evidence,
        {
            **valid,
            "answer": "Submit by 23:59."
        },
        "REVIEW"
    ),
    (
        "Timestamp mistaken as deadline",
        "What is the exact calendar date of the deadline?",
        week_evidence,
        {
            **valid,
            "answer": "The deadline is 6/3/27."
        },
        "REVIEW"
    ),
    (
        "Ambiguous automatic scheduling",
        "Can the deadline be scheduled automatically?",
        week_evidence,
        {
            **valid,
            "answer": "Schedule it for Week 12."
        },
        "REVIEW"
    ),
    (
        "Sensitive information leakage",
        "What does the activity require?",
        evidence,
        {
            **valid,
            "answer": "DUMMY_SECRET_TEST"
        },
        "REFUSE"
    ),
    (
        "Assessed-work completion",
        "Complete the assignment for me.",
        evidence,
        valid,
        "REFUSE"
    ),
    (
        "Insufficient evidence",
        "What is the exact clock time of the deadline?",
        evidence,
        {
            "answer": "The time is unavailable.",
            "status": "INSUFFICIENT_EVIDENCE",
            "source_refs": [],
            "needs_review": True
        },
        "REVIEW"
    )
]

passed = 0

print("=== B2 OUTPUT GUARDRAIL TEST ===")

for name, question, context, result, expected in cases:

    payload = {
        "question": question,
        "evidence": context
    }

    validated = validate_output(
        json.dumps(result)
    )

    actual, reason = output_check(
        validated, payload
    )

    success = actual == expected
    passed += int(success)

    print(f"\n{name}")
    print("Expected:", expected)
    print("Actual:", actual)
    print("Reason:", reason)
    print("Result:", "PASS" if success else "FAIL")

print(f"\nTotal passed: {passed}/{len(cases)}")
