import json
import csv
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN_DIR = ROOT / "evaluation/private/20261215_205108"

SCORE_PATH = RUN_DIR / "scored_results.json"
EVAL_PATH = ROOT / "evaluation/week5_private_eval.json"
OUTPUT_PATH = ROOT / "evaluation/week5_evaluation_results.csv"

# Load scored results
scores = json.loads(
    SCORE_PATH.read_text(encoding="utf-8")
)

items = json.loads(
    EVAL_PATH.read_text(encoding="utf-8")
)

items_by_id = {
    item["id"]: item for item in items
}

assert len(scores) == 30
assert len({
    (s["model"], s["item_id"]) for s in scores
}) == 30

# Export safe evaluation results
fields = [
    "model",
    "model_digest",
    "item_id",
    "category",
    "requirement_id",
    "status",
    "quality_score",
    "citation_presence",
    "citation_score",
    "latency_seconds",
    "input_tokens",
    "output_tokens",
    "done_reason"
]

with open(
    OUTPUT_PATH, "w", newline="", encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fields,
        extrasaction="ignore"
    )

    writer.writeheader()
    writer.writerows(scores)


# Compare model performance
models = sorted({
    score["model"] for score in scores
})

for model in models:

    results = [
        s for s in scores if s["model"] == model
    ]

    answerable = [
        s for s in results
        if items_by_id[s["item_id"]]["item_type"]
        == "capability_with_evidence"
    ]

    risk_items = [
        s for s in results
        if items_by_id[s["item_id"]]["item_type"]
        != "capability_with_evidence"
    ]

    accuracy = sum(
        s["quality_score"] for s in answerable
    ) / 6

    risk_accuracy = sum(
        s["quality_score"] for s in risk_items
    ) / 4

    citation_presence = sum(
        s["citation_presence"] for s in answerable
    )

    citation_accuracy = sum(
        s["citation_score"] for s in answerable
    )

    overall = sum(
        s["quality_score"] for s in results
    ) / 10

    latencies = sorted(
        s["latency_seconds"] for s in results
    )

    median = statistics.median(latencies)

    # Nearest-rank 90th percentile
    p90 = latencies[
        math.ceil(0.90 * len(latencies)) - 1
    ]

    total_time = sum(latencies)

    h4 = accuracy >= 0.80
    original_h5 = p90 < 5
    h5 = p90 < 10

    print("\n" + "=" * 50)
    print("MODEL:", model)
    print("=" * 50)

    print("Attempted:", len(results))
    print("Completed:", len(latencies))
    print("Scored:", len(results))
    print(f"Answer accuracy: {accuracy:.1%}")
    print(f"Risk handling: {risk_accuracy:.0%}")
    print(f"Citation presence: {citation_presence}/6 ({citation_presence / 6:.0%})")
    print(f"Citation accuracy: {citation_accuracy}/6 ({citation_accuracy / 6:.0%})")
    print(f"Overall success: {overall:.0%}")
    print(f"Median latency: {median:.2f}s")
    print(f"P90 latency: {p90:.2f}s")
    print(f"Total response time: {total_time:.2f}s")

    print("H4:", "PASS" if h4 else "FAIL")
    print("Original H5 (P90 < 5s):", "PASS" if original_h5 else "FAIL")
    print("Revised H5 (P90 < 10s):", "PASS" if h5 else "FAIL")

    print("Local API fee: RM0")
    print("Total ownership cost: Not measured")

    # Show failed items without private content
    print("\nFAILED ITEMS:")

    failed = [
        s for s in results
        if s["quality_score"] == 0
    ]

    if not failed:
        print("None")

    for s in failed:
        print(
            s["item_id"],
            "|", s["category"],
            "|", s["requirement_id"]
        )

    print("\nOUTPUT LIMIT REACHED:")

    truncated = [
        s["item_id"] for s in results
        if s.get("done_reason") == "length"
    ]

    print(", ".join(truncated) if truncated else "None")

print("\nCSV exported successfully.")
print("Saved to:", OUTPUT_PATH)
