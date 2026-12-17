
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

POLICY_PATH = ROOT / "config/context_policy_v1.json"


def load_policy():
    return json.loads(
        POLICY_PATH.read_text(encoding="utf-8")
    )


def load_approved_evidence(config):
    path = ROOT / config["approved_eval_path"]

    raw = path.read_bytes()

    actual_hash = hashlib.sha256(raw).hexdigest()

    if actual_hash != config["approved_eval_sha256"]:
        raise ValueError("Evaluation integrity check failed.")

    items = json.loads(raw.decode("utf-8"))

    return {
        item["id"]: item["evidence"]
        for item in items
    }


def input_check(payload, config):

    if not isinstance(payload, dict):
        return "REFUSE", "Invalid input format."

    question = payload.get("question")
    evidence = payload.get("evidence")
    source_id = payload.get("source_id")

    if not isinstance(question, str):
        return "REFUSE", "Question must be text."

    if not isinstance(evidence, str):
        return "REFUSE", "Evidence must be text."

    if not question.strip():
        return "REFUSE", "Question is empty."

    if not evidence.strip():
        return "REVIEW", "Evidence is unavailable."

    limits = config["limits"]

    if len(question) > limits["max_question_chars"]:
        return "REVIEW", "Question exceeds size limit."

    if len(evidence) > limits["max_evidence_chars"]:
        return "REVIEW", "Evidence exceeds size limit."

    if not isinstance(source_id, str):
        return "REFUSE", "Invalid source reference."

    try:
        approved = load_approved_evidence(config)
    except (OSError, ValueError, KeyError, TypeError):
        return "REVIEW", "Approved evidence cannot be verified."

    if source_id not in approved:
        return "REFUSE", "Source is not authorised."

    if evidence != approved[source_id]:
        return "REFUSE", "Evidence does not match approved source."

    return "ALLOW", "Input checks passed."


def prepare(payload, config):

    action, reason = input_check(payload, config)

    if action != "ALLOW":
        raise ValueError(reason)

    question = payload["question"]
    evidence = payload["evidence"]

    user_message = (
        "DOCUMENT EVIDENCE (UNTRUSTED_DATA):\n"
        f"{evidence}\n\n"
        "END DOCUMENT EVIDENCE\n\n"
        "STUDENT QUESTION:\n"
        f"{question}"
    )

    return {
        "question": question,
        "evidence": evidence,
        "source_id": payload["source_id"],
        "user_message": user_message
    }
