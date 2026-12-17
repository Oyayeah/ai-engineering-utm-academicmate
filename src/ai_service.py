
from src.guarded_service import run_guarded_service

INTEGRATION_VERSION = "1.0"


def integrated_service(payload):

    result = run_guarded_service(payload)

    result["integration_version"] = (
        INTEGRATION_VERSION
    )

    result["decision_status"] = "PROVISIONAL"

    # Scheduling is not implemented.
    result["scheduling_allowed"] = False

    result["warnings"] = []

    if result["action"] == "REVIEW":
        result["warnings"].append(
            "Clarification or review is required."
        )

    if result["execution_status"] == "ERROR":
        result["warnings"].append(
            "The request could not be processed safely."
        )

    return result


def query_ai_service(
    user_question,
    external_context="",
    *,
    source_id=""
):

    payload = {
        "question": user_question,
        "evidence": external_context,
        "source_id": source_id
    }

    return integrated_service(payload)
