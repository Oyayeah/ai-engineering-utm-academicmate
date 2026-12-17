
import json
import hashlib
import subprocess
from datetime import datetime
from pathlib import Path

from src.context_policy import (
    load_policy,
    load_approved_evidence
)

from src.prompt_integration import (
    PROJECT_CONFIGS,
    MODEL_ID,
    run_configuration
)

from src.ollama_adapter import (
    OPTIONS,
    api_request,
    ask_model
)

ROOT = Path(__file__).resolve().parents[1]


def main():

    # Verify approved evaluation data
    policy = load_policy()
    load_approved_evidence(policy)

    eval_path = ROOT / policy["approved_eval_path"]

    items = json.loads(
        eval_path.read_text(encoding="utf-8")
    )

    assert len(items) == 10
    assert len({i["id"] for i in items}) == 10

    # Verify prompt files
    prompt_hashes = {}

    for config_id, config in PROJECT_CONFIGS.items():

        path = ROOT / config["prompt_path"]
        raw = path.read_bytes()

        assert raw.decode("utf-8").strip(), (
            f"{config_id} prompt is empty"
        )

        prompt_hashes[config_id] = (
            hashlib.sha256(raw).hexdigest()
        )

    assert len(set(prompt_hashes.values())) == 3

    # Verify selected model
    models = api_request("/api/tags")["models"]

    selected = next(
        m for m in models
        if m["name"] == MODEL_ID
    )

    # Prepare private output directory
    run_id = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    output_dir = (
        ROOT / "evaluation/private"
        / f"week6_{run_id}"
    )

    raw_path = output_dir / "raw_results.jsonl"
    metadata_path = output_dir / "run_metadata.json"

    # Stop if private results are not Git-ignored
    for path in [raw_path, metadata_path]:

        check = subprocess.run(
            [
                "git", "check-ignore", "-q",
                str(path.relative_to(ROOT))
            ],
            cwd=ROOT
        )

        if check.returncode != 0:
            raise RuntimeError(
                "Private output path is not Git-ignored."
            )

    output_dir.mkdir(parents=True, exist_ok=False)

    # One unscored model warm-up
    warmup, warmup_time = ask_model(
        MODEL_ID,
        "What colour is the box?",
        "Practice document, page 1: The box is blue."
    )

    assert warmup["message"]["content"].strip()

    metadata = {
        "run_id": run_id,
        "model": MODEL_ID,
        "model_digest": selected["digest"],
        "ollama_version": api_request("/api/version"),
        "options": OPTIONS,
        "configurations": PROJECT_CONFIGS,
        "prompt_hashes": prompt_hashes,
        "policy_sha256": hashlib.sha256(
            (ROOT / "config/context_policy_v1.json")
            .read_bytes()
        ).hexdigest(),
        "evaluation_sha256": hashlib.sha256(
            eval_path.read_bytes()
        ).hexdigest(),
        "planned_executions": 30,
        "warmup_seconds": warmup_time,
        "execution_order": "Item first, V1-V3",
        "latency_boundary": (
            "Inference and preliminary service time"
        )
    }

    metadata_path.write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8"
    )

    print("=== A3: PROMPT COMPARISON ===")
    print("Model:", MODEL_ID)
    print("Run ID:", run_id)
    print("Planned executions: 30\n")

    completed = 0
    errors = 0

    # Run each item with all three configurations
    with raw_path.open("w", encoding="utf-8") as file:

        for item in items:

            payload = {
                "source_id": item["id"],
                "question": item["question"],
                "evidence": item["evidence"]
            }

            for config_id in PROJECT_CONFIGS:

                result = run_configuration(
                    payload,
                    config_id
                )

                result["item_id"] = item["id"]
                result["model_digest"] = selected["digest"]
                result["prompt_sha256"] = (
                    prompt_hashes[config_id]
                )

                file.write(
                    json.dumps(
                        result,
                        ensure_ascii=False
                    ) + "\n"
                )

                file.flush()

                completed += 1

                if result["execution_status"] == "ERROR":
                    errors += 1

                latency = result.get(
                    "inference_seconds", 0
                )

                print(
                    f"[{completed}/30]",
                    config_id,
                    item["id"],
                    result["execution_status"],
                    f"{latency:.2f}s",
                    result.get("done_reason", "N/A")
                )

    print("\n=== EXECUTION SUMMARY ===")
    print("Recorded:", completed)
    print("Technical errors:", errors)
    print("Private results:", raw_path.relative_to(ROOT))
    print("Metadata:", metadata_path.relative_to(ROOT))
    print("Manual scoring: PENDING")


if __name__ == "__main__":
    main()
