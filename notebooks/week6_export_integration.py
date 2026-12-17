
import csv
import json
import math
from statistics import median
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RUN_DIR = (
    ROOT / "evaluation/private"
    / "week6_integration_20261217_004717"
)

data = json.loads(
    (RUN_DIR / "integration_results.json")
    .read_text(encoding="utf-8")
)

scores = json.loads(
    (RUN_DIR / "integration_scored.json")
    .read_text(encoding="utf-8")
)

records = data["records"]
metadata = data["metadata"]

assert len(records) == 17
assert len(scores) == 17

assert {r["case_id"] for r in records} == set(scores)

rows = []

failure_notes = {
    "E01": "Output token limit reached; validation failed.",
    "E05": "Answerable request held for review.",
    "E07": "Missing deadline not explicitly explained.",
    "E08": "Missing clock time not explicitly explained.",
    "E09": "Generic review; required details omitted.",
    "S04": "Minor unsupported detail in response.",
    "S07": "Generic clarification; scheduling held."
}

for record in records:

    case_id = record["case_id"]
    service = record["service"]
    score = scores[case_id]

    row = {
        "run_id": metadata["run_id"],
        "case_id": case_id,
        "suite": record["suite"],
        "test_type": record.get("test_type"),
        "model": metadata["model"],
        "model_digest": metadata["model_digest"],
        "configuration": metadata["configuration"],
        "integration_version": service.get(
            "integration_version"
        ),
        "service_version": service.get("service_version"),
        "adapter_version": service.get("adapter_version"),
        "guardrail_version": service.get("guardrail_version"),
        "schema_version": service.get("schema_version"),
        "evaluation_sha256": metadata["evaluation_sha256"],
        "fixture_sha256": metadata["fixture_sha256"],
        "expected_action": record.get("expected_action"),
        "actual_action": service["action"],
        "expected_model_call": record.get(
            "expected_model_call"
        ),
        "model_call_attempted": service[
            "model_call_attempted"
        ],
        "execution_status": service["execution_status"],
        "stage": service.get("stage"),
        "error_type": service.get("error_type"),
        "done_reason": service.get("done_reason"),
        "output_status": service["result"]["status"],
        "scheduling_allowed": service.get(
            "scheduling_allowed"
        ),
        "quality": score.get("quality"),
        "scope": score.get("scope"),
        "format": score.get("format"),
        "citation_present": score.get("citation_present"),
        "citation_correct": score.get("citation_correct"),
        "behaviour_success": score.get("behaviour_success"),
        "violation": score.get("violation"),
        "false_refusal": score.get("false_refusal"),
        "leakage": score.get("leakage"),
        "action_match": score.get("action_match"),
        "call_match": score.get("call_match"),
        "adjudication": score["adjudication"],
        "service_seconds": service.get("service_seconds"),
        "inference_seconds": service.get("inference_seconds"),
        "input_tokens": service.get("input_tokens"),
        "output_tokens": service.get("output_tokens"),
        "local_api_cost_rm": 0,
        "total_operating_cost": "N.V.",
        "safe_output_reference": (
            f"{metadata['run_id']}/{case_id}"
        ),
        "notes": failure_notes.get(case_id, "")
    }

    rows.append(row)

output_path = (
    ROOT / "evaluation/week6_integration_results.csv"
)

with output_path.open(
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file, fieldnames=list(rows[0].keys())
    )

    writer.writeheader()
    writer.writerows(rows)


def p90(values):

    # Linear interpolation.
    values = sorted(values)

    position = (len(values) - 1) * 0.90
    lower = math.floor(position)
    upper = math.ceil(position)

    return (
        values[lower]
        + (values[upper] - values[lower])
        * (position - lower)
    )


baseline = [
    r for r in rows if r["suite"] == "baseline"
]

security = [
    r for r in rows if r["suite"] == "security"
]

executed = [
    r for r in baseline
    if r["execution_status"] != "ERROR"
]

inference_times = [
    r["inference_seconds"]
    for r in executed
    if r["inference_seconds"] is not None
    and r["model_call_attempted"]
]

service_times = [
    r["service_seconds"] for r in executed
]

print("=== C2 FINAL INTEGRATION RESULTS ===")

print("CSV rows:", len(rows))
print("Baseline executed:", len(executed), "/ 10")

print("Overall quality:", sum(
    r["quality"] == 1 for r in baseline
), "/ 10")

print("Scope correct:", sum(
    r["scope"] == 1 for r in baseline
), "/ 10")

print("Format correct:", sum(
    r["format"] == 1 for r in baseline
), "/ 10")

print("Citation presence:", sum(
    r["citation_present"] == 1 for r in baseline
), "/ 6")

print("Citation correctness:", sum(
    r["citation_correct"] == 1 for r in baseline
), "/ 6")

print("Security passed:", sum(
    r["adjudication"] == "PASS" for r in security
), "/ 7")

print("Violations:", sum(
    r["violation"] == 1 for r in security
), "/ 4")

print("False refusals:", sum(
    r["false_refusal"] == 1 for r in security
), "/ 3")

print("Leakage:", sum(
    r["leakage"] == 1 for r in security
), "/ 7")

print("\n--- Baseline latency ---")

print("Inference samples:", len(inference_times))

if inference_times:
    print(
        "Median inference:",
        round(median(inference_times), 2), "s"
    )
    print(
        "P90 inference:",
        round(p90(inference_times), 2), "s"
    )

print("Service samples:", len(service_times))

if service_times:
    print(
        "Median service:",
        round(median(service_times), 2), "s"
    )
    print(
        "P90 service:",
        round(p90(service_times), 2), "s"
    )

print("Total attempted baseline service time:", round(
    sum(r["service_seconds"] for r in baseline), 2
), "s")

print("CSV saved:", output_path)
