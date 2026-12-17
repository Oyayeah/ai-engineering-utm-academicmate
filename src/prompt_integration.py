
import time
from pathlib import Path

from src.context_policy import (
    load_policy,
    input_check,
    prepare
)

from src.ollama_adapter import (
    api_request,
    OPTIONS
)

ROOT = Path(__file__).resolve().parents[1]

MODEL_ID = "ministral-3:3b"

PROJECT_CONFIGS = {
    "V1": {
        "version": "1.0",
        "name": "Basic",
        "prompt_path": "prompts/prompt_v1.txt"
    },
    "V2": {
        "version": "1.0",
        "name": "Explicit",
        "prompt_path": "prompts/prompt_v2.txt"
    },
    "V3": {
        "version": "1.0",
        "name": "Decomposed",
        "prompt_path": "prompts/prompt_v3.txt"
    }
}


def invoke(prepared, config_id):

    config = PROJECT_CONFIGS[config_id]

    system_prompt = (
        ROOT / config["prompt_path"]
    ).read_text(encoding="utf-8")

    if not system_prompt.strip():
        raise ValueError("System prompt is empty.")

    payload = {
        "model": MODEL_ID,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": prepared["user_message"]
            }
        ],
        "stream": False,
        "keep_alive": "10m",
        "options": OPTIONS.copy()
    }

    start = time.perf_counter()

    response = api_request("/api/chat", payload)

    elapsed = time.perf_counter() - start

    return response, elapsed


def run_configuration(payload, config_id):

    start = time.perf_counter()

    result = {
        "configuration": config_id,
        "model": MODEL_ID,
        "model_called": False
    }

    try:
        policy = load_policy()

        action, reason = input_check(payload, policy)

        result["action"] = action

        if action != "ALLOW":
            result.update({
                "execution_status": "HANDLED",
                "reason": reason
            })
            return result

        prepared = prepare(payload, policy)

        result["model_called"] = True

        response, elapsed = invoke(
            prepared,
            config_id
        )

        answer = response["message"]["content"]

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Empty or invalid response.")

        result.update({
            "execution_status": "OK",
            "output": answer,
            "inference_seconds": elapsed,
            "input_tokens": response.get(
                "prompt_eval_count"
            ),
            "output_tokens": response.get(
                "eval_count"
            ),
            "done_reason": response.get(
                "done_reason"
            )
        })

    except Exception as error:
        result.update({
            "execution_status": "ERROR",
            "action": "REVIEW",
            "error_type": type(error).__name__
        })

    finally:
        result["service_seconds"] = (
            time.perf_counter() - start
        )

    return result
