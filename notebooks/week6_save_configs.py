
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RUN_DIR = ROOT / "evaluation/private/week6_20261216_232325"

metadata = json.loads(
    (RUN_DIR / "run_metadata.json").read_text(encoding="utf-8")
)

configs = {
    "version": "1.0",
    "project": "AcademicMate",
    "model": metadata["model"],
    "model_digest": metadata["model_digest"],
    "runtime": "Ollama",
    "access": "Local",
    "options": metadata["options"],
    "context_policy": "config/context_policy_v1.json",
    "context_policy_sha256": metadata["policy_sha256"],
    "evaluation_sha256": metadata["evaluation_sha256"],
    "configurations": {},
    "selected_configuration": "V1",
    "decision_status": "PROVISIONAL",
    "decision_reason": (
        "Highest task quality and overall success, "
        "but risk handling and latency require improvement."
    ),
    "comparison_evidence": (
        "evaluation/week6_prompt_context_comparison.csv"
    )
}

names = {
    "V1": "Basic Prompt",
    "V2": "Explicit Rules",
    "V3": "Decomposed Instructions"
}

for config_id, name in names.items():

    prompt_path = (
        ROOT / "prompts" / f"prompt_{config_id.lower()}.txt"
    )

    configs["configurations"][config_id] = {
        "name": name,
        "version": "1.0",
        "prompt_path": prompt_path.relative_to(ROOT).as_posix(),
        "prompt_sha256": hashlib.sha256(
            prompt_path.read_bytes()
        ).hexdigest()
    }

output_path = ROOT / "config/integration_configs_v1.json"

output_path.write_text(
    json.dumps(configs, indent=2),
    encoding="utf-8"
)

print("Configuration record saved:", output_path)
print("Selected configuration: V1")
print("Decision status: PROVISIONAL")
