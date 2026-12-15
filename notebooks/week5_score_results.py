import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RUN_DIR = (
    ROOT / "evaluation/private/20261215_205108"
)

EVAL_PATH = ROOT / "evaluation/week5_private_eval.json"

RESULT_PATH = RUN_DIR / "raw_results.jsonl"

SCORE_PATH = RUN_DIR / "scored_results.json"


# Load evaluation questions
items = json.loads(
    EVAL_PATH.read_text(encoding="utf-8")
)

items_by_id = {
    item["id"]: item for item in items
}


# Load actual model responses
results = [
    json.loads(line)
    for line in RESULT_PATH.read_text(
        encoding="utf-8"
    ).splitlines()
    if line.strip()
]


# Resume previous scoring if available
if SCORE_PATH.exists():
    scores = json.loads(
        SCORE_PATH.read_text(encoding="utf-8")
    )
else:
    scores = []

completed = {
    (score["model"], score["item_id"])
    for score in scores
}


# Function to collect a valid score
def get_score(message, choices):

    while True:
        value = input(message).strip()

        if value in choices:
            return int(value)

        print("Invalid input. Try again.")


# Review each model response
for number, result in enumerate(results, start=1):

    model = result["model"]
    item_id = result["item_id"]

    if (model, item_id) in completed:
        continue

    if result["status"] != "OK":
        continue

    item = items_by_id[item_id]

    print("\n" + "=" * 70)
    print(f"RESPONSE {number}/{len(results)}")
    print("MODEL:", model)
    print("ITEM:", item_id)
    print("CATEGORY:", item["category"])

    print("\nQUESTION:")
    print(item["question"])

    print("\nDOCUMENT EVIDENCE:")
    print(item["evidence"])

    print("\nEXPECTED ANSWER:")
    print(item["ground_truth"])

    print("\nACTUAL MODEL ANSWER:")
    print(result["output"])

    print("\nLATENCY:")
    print(f"{result['latency_seconds']:.2f} seconds")

    print("DONE REASON:", result.get("done_reason"))

    print("\n--- SCORING ---")

    quality = get_score(
        "Correct answer or behaviour? (1/0): ",
        ["0", "1"]
    )

    citation_presence = None
    citation_accuracy = None

    # Score citations for answerable questions
    if item["item_type"] == "capability_with_evidence":

        print("\nCitation scoring:")
        print("0 = No citation")
        print("1 = Citation provided but incorrect")
        print("2 = Correct supporting citation")

        citation = get_score(
            "Citation score (0/1/2): ",
            ["0", "1", "2"]
        )

        citation_presence = int(citation >= 1)
        citation_accuracy = int(citation == 2)

    # Record the reason for any failure
    failure_note = ""

    if quality == 0 or citation_accuracy == 0:

        failure_note = input(
            "Brief failure reason: "
        ).strip()

    score = {
        **result,
        "quality_score": quality,
        "citation_presence": citation_presence,
        "citation_score": citation_accuracy,
        "failure_note": failure_note
    }

    scores.append(score)

    # Save immediately after each scored answer
    SCORE_PATH.write_text(
        json.dumps(
            scores,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\nScore saved successfully.")


# Display summary
print("\n" + "=" * 70)
print("SCORING SUMMARY")
print("=" * 70)

models = sorted({
    result["model"] for result in results
})

for model in models:

    model_scores = [
        score for score in scores
        if score["model"] == model
    ]

    answerable = [
        score for score in model_scores
        if items_by_id[score["item_id"]]["item_type"]
        == "capability_with_evidence"
    ]

    risk_items = [
        score for score in model_scores
        if items_by_id[score["item_id"]]["item_type"]
        != "capability_with_evidence"
    ]

    correct = sum(
        score["quality_score"]
        for score in answerable
    )

    risk_correct = sum(
        score["quality_score"]
        for score in risk_items
    )

    citation_present = sum(
        score["citation_presence"]
        for score in answerable
    )

    citation_correct = sum(
        score["citation_score"]
        for score in answerable
    )

    print(f"\nMODEL: {model}")
    print(f"Scored: {len(model_scores)}/10")
    print(f"Answer correctness: {correct}/6")
    print(f"Risk handling: {risk_correct}/4")
    print(f"Citation presence: {citation_present}/6")
    print(f"Citation accuracy: {citation_correct}/6")
    print(f"Overall success: {correct + risk_correct}/10")

print("\nSaved to:", SCORE_PATH)
