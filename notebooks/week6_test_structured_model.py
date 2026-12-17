
from src.structured_adapter import invoke_structured
from src.output_validation import validate_output, safe_review

# Synthetic technical smoke tests only.
# Not part of the original A3 evaluation.

evidence = (
    "[Source: Practice document | Page: 1]\n"
    "The box is blue."
)

cases = [
    {
        "id": "B1-SMOKE-01",
        "question": "What colour is the box?",
        "expected_status": "ANSWERED"
    },
    {
        "id": "B1-SMOKE-02",
        "question": "What is the weight of the box?",
        "expected_status": "INSUFFICIENT_EVIDENCE"
    }
]

print("=== B1 STRUCTURED MODEL TEST ===")

passed = 0

for case in cases:

    prepared = {
        "user_message": (
            "DOCUMENT EVIDENCE (UNTRUSTED_DATA):\n"
            + evidence
            + "\n\nEND DOCUMENT EVIDENCE\n\n"
            + "STUDENT QUESTION:\n"
            + case["question"]
        )
    }

    print(f"\nTest: {case['id']}")

    try:
        response, elapsed = invoke_structured(prepared)

        print(f"Inference latency: {elapsed:.2f}s")
        print("Done reason:", response.get("done_reason"))
        print("Input tokens:", response.get("prompt_eval_count"))
        print("Output tokens:", response.get("eval_count"))

        if response.get("done_reason") != "stop":
            raise ValueError("Incomplete model output")

        raw = response["message"]["content"]

        result = validate_output(raw)

        print("Schema validation: PASS")
        print("Answer:", result["answer"])
        print("Status:", result["status"])
        print("Source references:", result["source_refs"])
        print("Needs review:", result["needs_review"])

        success = (
            result["status"] == case["expected_status"]
        )

        if case["id"] == "B1-SMOKE-01":
            success = (
                success
                and "blue" in result["answer"].lower()
                and bool(result["source_refs"])
            )

        passed += int(success)

        print("Behaviour:", "PASS" if success else "FAIL")

    except Exception as error:

        print("Test: FAIL")
        print("Error type:", type(error).__name__)
        print("Safe response:", safe_review())

print(f"\nTotal passed: {passed}/{len(cases)}")
