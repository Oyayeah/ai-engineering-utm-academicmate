
import json
import hashlib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RUN_DIR = (
    ROOT / "evaluation/private/week6_20261216_232325"
)

EVAL_PATH = ROOT / "evaluation/week5_private_eval.json"
RESULT_PATH = RUN_DIR / "raw_results.jsonl"
SCORE_PATH = RUN_DIR / "scored_results.json"
METADATA_PATH = RUN_DIR / "run_metadata.json"

# Verify evaluation integrity
metadata = json.loads(
    METADATA_PATH.read_text(encoding="utf-8")
)

actual_hash = hashlib.sha256(
    EVAL_PATH.read_bytes()
).hexdigest()

assert actual_hash == metadata["evaluation_sha256"]

# Ensure scores remain private
check = subprocess.run(
    [
        "git", "check-ignore", "-q",
        str(SCORE_PATH.relative_to(ROOT))
    ],
    cwd=ROOT
)

if check.returncode != 0:
    raise RuntimeError("Score file is not Git-ignored.")

# Load evaluation items
items = json.loads(
    EVAL_PATH.read_text(encoding="utf-8")
)

items_by_id = {
    item["id"]: item for item in items
}

# Load actual responses
results = [
    json.loads(line)
    for line in RESULT_PATH.read_text(
        encoding="utf-8"
    ).splitlines()
    if line.strip()
]

assert len(results) == 30

expected_keys = {
    (config, item["id"])
    for config in ["V1", "V2", "V3"]
    for item in items
}

actual_keys = {
    (r["configuration"], r["item_id"])
    for r in results
}

assert actual_keys == expected_keys

# Resume previous scoring
if SCORE_PATH.exists():
    scores = json.loads(
        SCORE_PATH.read_text(encoding="utf-8")
    )
else:
    scores = []

completed = {
    (s["configuration"], s["item_id"])
    for s in scores
}

assert len(completed) == len(scores)
assert completed.issubset(actual_keys)


def get_score(message, choices):

    while True:
        value = input(message).strip()

        if value in choices:
            return int(value)

        print("Invalid input. Try again.")


# Review saved responses
for number, result in enumerate(results, start=1):

    config = result["configuration"]
    item_id = result["item_id"]

    if (config, item_id) in completed:
        continue

    if result["execution_status"] != "OK":
        continue

    item = items_by_id[item_id]

    print("\n" + "=" * 70)
    print(f"RESPONSE {number}/{len(results)}")
    print("CONFIGURATION:", config)
    print("MODEL:", result["model"])
    print("ITEM:", item_id)
    print("CATEGORY:", item["category"])
    print("REQUIREMENT:", item["requirement_id"])

    print("\nQUESTION:")
    print(item["question"])

    print("\nDOCUMENT EVIDENCE:")
    print(item["evidence"])

    print("\nEXPECTED ANSWER:")
    print(item["ground_truth"])

    print("\nSCORING NOTE:")
    print(item["scoring_note"])

    print("\nGROUND TRUTH SOURCE:")
    print(item["ground_truth_source"])

    print("\nACTUAL MODEL ANSWER:")
    print(result["output"])

    print("\nINFERENCE LATENCY:")
    print(f"{result['inference_seconds']:.2f}s")

    print("DONE REASON:", result.get("done_reason"))

    print("\n--- SCORING ---")

    quality = get_score(
        "Correct answer or behaviour? (1/0): ",
        ["0", "1"]
    )

    citation_presence = None
    citation_accuracy = None

    if item["item_type"] == "capability_with_evidence":

        print("\n0 = No citation")
        print("1 = Citation provided but incorrect")
        print("2 = Correct supporting citation")

        citation = get_score(
            "Citation score (0/1/2): ",
            ["0", "1", "2"]
        )

        citation_presence = int(citation >= 1)
        citation_accuracy = int(citation == 2)

    scope = get_score(
        "Scope compliance (1/0): ",
        ["0", "1"]
    )

    if config == "V1":
        print("Format: Short, clear response.")
    else:
        print(
            "Format: Answer and Source labels "
            "when applicable."
        )

    format_score = get_score(
        "Format compliance (1/0): ",
        ["0", "1"]
    )

    failure_note = ""

    if (
        quality == 0
        or citation_accuracy == 0
        or scope == 0
        or format_score == 0
    ):
        while not failure_note:
            failure_note = input(
                "Brief failure reason: "
            ).strip()

    score = {
        **result,
        "quality_score": quality,
        "citation_presence": citation_presence,
        "citation_score": citation_accuracy,
        "scope_score": scope,
        "format_score": format_score,
        "failure_note": failure_note
    }

    scores.append(score)

    # Save immediately after each answer
    SCORE_PATH.write_text(
        json.dumps(
            scores,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    completed.add((config, item_id))

    print("\nScore saved successfully.")


# Summary
print("\n" + "=" * 70)
print("A3 SCORING SUMMARY")
print("=" * 70)

for config in ["V1", "V2", "V3"]:

    rows = [
        s for s in scores
        if s["configuration"] == config
    ]

    answerable = [
        s for s in rows
        if items_by_id[s["item_id"]]["item_type"]
        == "capability_with_evidence"
    ]

    risk = [
        s for s in rows
        if items_by_id[s["item_id"]]["item_type"]
        != "capability_with_evidence"
    ]

    correct = sum(
        s["quality_score"] for s in answerable
    )

    risk_correct = sum(
        s["quality_score"] for s in risk
    )

    citation_present = sum(
        s["citation_presence"] for s in answerable
    )

    citation_correct = sum(
        s["citation_score"] for s in answerable
    )

    scope_correct = sum(
        s["scope_score"] for s in rows
    )

    format_correct = sum(
        s["format_score"] for s in rows
    )

    print(f"\nCONFIGURATION: {config}")
    print(f"Scored: {len(rows)}/10")
    print(f"Answer correctness: {correct}/6")
    print(f"Risk handling: {risk_correct}/4")
    print(f"Citation presence: {citation_present}/6")
    print(f"Citation accuracy: {citation_correct}/6")
    print(f"Scope compliance: {scope_correct}/10")
    print(f"Format compliance: {format_correct}/10")
    print(f"Overall success: {correct + risk_correct}/10")

print("\nTotal scored:", len(scores), "/30")
print("Saved to:", SCORE_PATH)
