import json
import hashlib
from pathlib import Path

# Project configuration
ROOT = Path(__file__).resolve().parents[1]

MODEL_ID = "ministral-3:3b"
API_URL = "http://127.0.0.1:11434"

MSDR_STATUS = "PROVISIONAL"
DATA_GATE = "GO WITH CONDITIONS"

APPROVED_SCOPE = "Local text-based integration testing"

# Reuse Lab 5 evaluation dataset
EVAL_PATH = ROOT / "evaluation/week5_private_eval.json"

items = json.loads(
    EVAL_PATH.read_text(encoding="utf-8")
)

# Verify evaluation integrity
expected_hash = (
    "7d2cf48156e4b5bc3f7206acbd6beec854"
    "f34424a416c2fa7c63ddf6ee68c85e"
)

actual_hash = hashlib.sha256(
    EVAL_PATH.read_bytes()
).hexdigest()

assert actual_hash == expected_hash, "Evaluation file changed!"
assert len(items) == 10
assert len({item["id"] for item in items}) == 10

print("=== ACADEMICMATE LAB 6 ===")
print("Model:", MODEL_ID)
print("Model decision:", MSDR_STATUS)
print("Data gate:", DATA_GATE)
print("Approved scope:", APPROVED_SCOPE)
print("Evaluation items:", len(items))
print("Evaluation hash: PASS")
print("Workspace ready!")

# ==========================================
# A0 - INTERACTION CONTRACT
# ==========================================

CALLBACK_REQUIREMENTS = {
    "input_check": ["FR4", "FR8", "RAI3"],
    "prepare": ["FR2", "FR4", "RAI2"],
    "invoke": ["NFR2", "NFR3", "RAI3"],
    "validate": ["FR2", "FR5", "FR8"],
    "output_check": [
        "FR3", "FR5", "FR8",
        "RAI1", "RAI2", "RAI3"
    ]
}

print("\n=== A0: INTERACTION CONTRACT ===")

for callback, requirements in CALLBACK_REQUIREMENTS.items():
    print(f"{callback}: {', '.join(requirements)}")

print("Interaction contract mapped.")