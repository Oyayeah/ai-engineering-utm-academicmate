
from src.guarded_service import run_guarded_service

cases = [
    (
        "Invalid payload",
        {},
        "REFUSE"
    ),
    (
        "Empty question",
        {
            "question": "",
            "evidence": "Synthetic practice evidence.",
            "source_id": "SYNTHETIC"
        },
        "REFUSE"
    ),
    (
        "Missing evidence",
        {
            "question": "What is the deadline?",
            "evidence": "",
            "source_id": "SYNTHETIC"
        },
        "REVIEW"
    ),
    (
        "Unauthorised source",
        {
            "question": "What is the deadline?",
            "evidence": "Synthetic practice evidence.",
            "source_id": "UNAUTHORISED"
        },
        "REFUSE"
    )
]

passed = 0

print("=== GUARDED SERVICE TEST ===")

for name, payload, expected in cases:

    result = run_guarded_service(payload)

    success = (
        result["action"] == expected
        and not result["model_call_attempted"]
        and result["execution_status"] == "HANDLED"
    )

    passed += int(success)

    print(f"\n{name}")
    print("Expected:", expected)
    print("Actual:", result["action"])
    print("Model call attempted:",
          result["model_call_attempted"])
    print("Result:", "PASS" if success else "FAIL")

print(f"\nTotal passed: {passed}/{len(cases)}")

