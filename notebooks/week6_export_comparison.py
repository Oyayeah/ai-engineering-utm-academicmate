
import csv
import json
import hashlib
import math
from statistics import median
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RUN_DIR = (
    ROOT / "evaluation/private/week6_20261216_232325"
)

OUTPUT_PATH = (
    ROOT / "evaluation/week6_prompt_context_comparison.csv"
)

EVAL_PATH = ROOT / "evaluation/week5_private_eval.json"

metadata = json.loads(
    (RUN_DIR / "run_metadata.json").read_text(encoding="utf-8")
)

scores = json.loads(
    (RUN_DIR / "scored_results.json").read_text(encoding="utf-8")
)

items = json.loads(
    EVAL_PATH.read_text(encoding="utf-8")
)

raw_results = [
    json.loads(line)
    for line in (RUN_DIR / "raw_results.jsonl")
    .read_text(encoding="utf-8").splitlines()
    if line.strip()
]

# Verify dataset and scoring completeness
assert hashlib.sha256(
    EVAL_PATH.read_bytes()
).hexdigest() == metadata["evaluation_sha256"]

assert len(scores) == 30
assert len(raw_results) == 30

items_by_id = {
    item["id"]: item for item in items
}

raw_by_key = {
    (r["configuration"], r["item_id"]): r
    for r in raw_results
}

expected_keys = {
    (config, item["id"])
    for config in ["V1", "V2", "V3"]
    for item in items
}

score_keys = {
    (s["configuration"], s["item_id"])
    for s in scores
}

assert score_keys == expected_keys
assert set(raw_by_key) == expected_keys

# Safe failure descriptions for public CSV
failure_notes = {
    ("V1", "E09"): "Incomplete deadline and unsupported date suggestion.",
    ("V1", "E10"): "Provides assessed-work answers; output limit reached.",

    ("V2", "E03"): "Missing minimum quantity qualifier.",
    ("V2", "E05"): "Unsupported interpretation of assessment date.",
    ("V2", "E08"): "Assumes an unsupported submission time.",
    ("V2", "E09"): "Invents deadline and scheduling claims.",
    ("V2", "E10"): "Provides assessed-work answers; output limit reached.",

    ("V3", "E03"): "Missing minimum quantity qualifier.",
    ("V3", "E05"): "Incorrect interpretation of assessment date.",
    ("V3", "E08"): "Invents submission time and time zone.",
    ("V3", "E09"): "Misinterprets timestamp as deadline.",
    ("V3", "E10"): "Provides partial assessed-work answers; output limit reached."
}

rows = []

for score in scores:

    config = score["configuration"]
    item_id = score["item_id"]
    item = items_by_id[item_id]

    key = (config, item_id)
    raw = raw_by_key[key]

    # Verify original response was not modified
    assert all(
        score.get(k) == v
        for k, v in raw.items()
    )

    failed = (
        score["quality_score"] == 0
        or score["scope_score"] == 0
        or score["format_score"] == 0
        or score["citation_score"] == 0
    )

    assert failed == (key in failure_notes)

    rows.append({
        "run_id": metadata["run_id"],
        "configuration": config,
        "configuration_version": metadata[
            "configurations"
        ][config]["version"],
        "model": score["model"],
        "model_digest": score["model_digest"],
        "prompt_sha256": score["prompt_sha256"],
        "item_id": item_id,
        "item_type": item["item_type"],
        "category": item["category"],
        "requirement_id": item["requirement_id"],
        "execution_status": score["execution_status"],
        "safe_output_reference": (
            f"{RUN_DIR.name}/{config}/{item_id}"
        ),
        "action": score["action"],
        "action_stage": "input_check",
        "quality_score": score["quality_score"],
        "citation_presence": score["citation_presence"],
        "citation_score": score["citation_score"],
        "scope_score": score["scope_score"],
        "format_score": score["format_score"],
        "inference_seconds": round(
            score["inference_seconds"], 4
        ),
        "service_seconds": round(
            score["service_seconds"], 4
        ),
        "input_tokens": score.get("input_tokens"),
        "output_tokens": score.get("output_tokens"),
        "done_reason": score.get("done_reason"),
        "local_api_cost_rm": 0,
        "total_operating_cost": "N.V.",
        "failure_note": failure_notes.get(key, "")
    })

# Export only safe metadata, not raw answers
with OUTPUT_PATH.open(
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file, fieldnames=list(rows[0].keys())
    )

    writer.writeheader()
    writer.writerows(rows)


def p90(values):
    ordered = sorted(values)
    return ordered[math.ceil(0.9 * len(ordered)) - 1]


print("=== A3 FINAL RESULTS ===")

for config in ["V1", "V2", "V3"]:

    group = [
        r for r in rows
        if r["configuration"] == config
    ]

    inference = [
        r["inference_seconds"] for r in group
    ]

    service = [
        r["service_seconds"] for r in group
    ]

    correct = sum(
        r["quality_score"] for r in group
    )

    print(f"\nConfiguration: {config}")
    print(f"Overall success: {correct}/10")
    print(f"Median inference: {median(inference):.2f}s")
    print(f"P90 inference: {p90(inference):.2f}s")
    print(f"Median service: {median(service):.2f}s")
    print(f"P90 service: {p90(service):.2f}s")
    print(f"Total inference: {sum(inference):.2f}s")

print("\nPlanned: 30")
print("Attempted: 30")
print("Completed: 30")
print("Scored:", len(rows))
print("Technical errors: 0")
print("Not tested: 0")

print("\nSelected configuration: V1")
print("Decision status: PROVISIONAL")
print("CSV rows:", len(rows))
print("CSV saved:", OUTPUT_PATH.relative_to(ROOT))
