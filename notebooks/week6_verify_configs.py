
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

run_dir = (
    ROOT / "evaluation/private/week6_20261216_232325"
)

metadata = json.loads(
    (run_dir / "run_metadata.json")
    .read_text(encoding="utf-8")
)

config = json.loads(
    (ROOT / "config/integration_configs_v1.json")
    .read_text(encoding="utf-8")
)


def sha256(path):
    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


print("=== CONFIGURATION INTEGRITY CHECK ===")

for config_id, item in config["configurations"].items():

    actual = sha256(ROOT / item["prompt_path"])

    assert actual == item["prompt_sha256"]
    assert actual == metadata["prompt_hashes"][config_id]

    print(f"{config_id} prompt: PASS")

assert sha256(
    ROOT / config["context_policy"]
) == metadata["policy_sha256"]

print("Context policy: PASS")

assert config["model"] == metadata["model"]
assert config["model_digest"] == metadata["model_digest"]
assert config["options"] == metadata["options"]
assert config["selected_configuration"] == "V1"

print("Model configuration: PASS")
print("Selected configuration: V1")
print("Integrity check: PASS")
