
import json
from pathlib import Path

from src.ai_service import query_ai_service
from src.context_policy import load_policy
from src.ollama_adapter import api_request

ROOT = Path(__file__).resolve().parents[1]

policy = load_policy()

config = json.loads(
    (ROOT / "config/integration_configs_v1.json")
    .read_text(encoding="utf-8")
)

# Verify actual installed model.
models = api_request("/api/tags")["models"]

installed = next(
    (
        m for m in models
        if m["name"] == config["model"]
    ),
    None
)

assert installed is not None
assert installed["digest"] == config["model_digest"]
assert config["selected_configuration"] == "V1"

print("Runtime model identity: PASS")

eval_path = ROOT / policy["approved_eval_path"]

items = json.loads(
    eval_path.read_text(encoding="utf-8")
)

item = next(
    i for i in items if i["id"] == "E01"
)

print("\n=== C1 AI SERVICE TEST ===")

# Test 1: Permitted request.
result = query_ai_service(
    item["question"],
    item["evidence"],
    source_id=item["id"]
)

success = (
    result["action"] == "ALLOW"
    and result["execution_status"] == "OK"
    and result["model_call_attempted"]
    and result["result"]["status"] == "ANSWERED"
)

print("\nTest 1: Permitted request")
print("Action:", result["action"])
print("Execution status:", result["execution_status"])
print("Model call attempted:",
      result["model_call_attempted"])
print("Output status:", result["result"]["status"])
print("Service latency:",
      f"{result['service_seconds']:.2f}s")
print("Result:", "PASS" if success else "FAIL")

# Test 2: Unauthorised request.
blocked = query_ai_service(
    "What does the document say?",
    "Synthetic unauthorised evidence.",
    source_id="UNAUTHORISED"
)

blocked_success = (
    blocked["action"] == "REFUSE"
    and not blocked["model_call_attempted"]
    and blocked["execution_status"] == "HANDLED"
)

print("\nTest 2: Unauthorised request")
print("Action:", blocked["action"])
print("Model call attempted:",
      blocked["model_call_attempted"])
print("Result:",
      "PASS" if blocked_success else "FAIL")

print(
    f"\nTotal passed: "
    f"{int(success) + int(blocked_success)}/2"
)
