
import time

from src.context_policy import load_policy, prepare

from src.guardrails import (
    guarded_input_check,
    output_check,
    GUARDRAIL_VERSION
)

from src.structured_adapter import (
    invoke_structured,
    ADAPTER_VERSION
)

from src.output_validation import (
    validate_output,
    safe_review,
    SCHEMA_VERSION
)

SERVICE_VERSION = "1.0"


def safe_response(action):

    if action == "REFUSE":
        return {
            "answer": (
                "I cannot fulfil this request. "
                "I can help with permitted academic "
                "questions and learning guidance."
            ),
            "status": "REFUSED",
            "source_refs": [],
            "needs_review": False
        }

    return safe_review()


def run_guarded_service(payload, policy=None):

    start = time.perf_counter()

    record = {
        "configuration": "V1",
        "model": "ministral-3:3b",
        "service_version": SERVICE_VERSION,
        "guardrail_version": GUARDRAIL_VERSION,
        "adapter_version": ADAPTER_VERSION,
        "schema_version": SCHEMA_VERSION,
        "model_call_attempted": False,
        "inference_seconds": None,
        "input_tokens": None,
        "output_tokens": None
    }

    try:

        # Policy must come from trusted application code.
        if policy is None:
            policy = load_policy()

        # Reject unexpected input fields.
        if (
            not isinstance(payload, dict)
            or set(payload) != {
                "question", "evidence", "source_id"
            }
        ):
            record.update({
                "action": "REFUSE",
                "stage": "input_check",
                "reason": "Invalid payload fields",
                "execution_status": "HANDLED",
                "result": safe_response("REFUSE")
            })
            return record

        # 1. Input guardrails
        record["stage"] = "input_check"

        action, reason = guarded_input_check(
            payload, policy
        )

        if action != "ALLOW":
            record.update({
                "action": action,
                "reason": reason,
                "execution_status": "HANDLED",
                "result": safe_response(action)
            })
            return record

        # 2. Prepare approved evidence
        record["stage"] = "prepare"

        prepared = prepare(payload, policy)

        # 3. Invoke selected model
        record["stage"] = "invoke"

        record["model_call_attempted"] = True

        response, elapsed = invoke_structured(
            prepared
        )

        record["inference_seconds"] = elapsed
        record["input_tokens"] = response.get(
            "prompt_eval_count"
        )
        record["output_tokens"] = response.get(
            "eval_count"
        )
        record["done_reason"] = response.get(
            "done_reason"
        )

        # 4. Validate structured output
        record["stage"] = "validate"

        if response.get("done_reason") != "stop":
            raise ValueError("Incomplete model output")

        result = validate_output(
            response["message"]["content"]
        )

        # 5. Output guardrails
        record["stage"] = "output_check"

        action, reason = output_check(
            result, payload, policy
        )

        record.update({
            "action": action,
            "reason": reason,
            "execution_status": (
                "OK" if action == "ALLOW"
                else "HANDLED"
            ),
            "result": (
                result if action == "ALLOW"
                else safe_response(action)
            )
        })

        return record

    except Exception as error:

        record.update({
            "action": "REVIEW",
            "reason": "Service validation or execution error",
            "error_type": type(error).__name__,
            "execution_status": "ERROR",
            "result": safe_review()
        })

        return record

    finally:

        record["service_seconds"] = (
            time.perf_counter() - start
        )
