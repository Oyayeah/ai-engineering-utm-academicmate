
import json
import time
import hashlib
from pathlib import Path

from src.ollama_adapter import api_request
from src.output_validation import load_schema

ROOT = Path(__file__).resolve().parents[1]

ADAPTER_VERSION = "1.1"


def invoke_structured(prepared):

    config = json.loads(
        (ROOT / "config/integration_configs_v1.json")
        .read_text(encoding="utf-8")
    )

    selected = config["selected_configuration"]
    selected_config = config["configurations"][selected]

    prompt_path = ROOT / selected_config["prompt_path"]

    prompt_bytes = prompt_path.read_bytes()

    if hashlib.sha256(prompt_bytes).hexdigest() != (
        selected_config["prompt_sha256"]
    ):
        raise ValueError("Selected prompt has changed")

    base_prompt = prompt_bytes.decode("utf-8")

    output_contract = (
        ROOT / "prompts/output_contract_v1_1.txt"
    ).read_text(encoding="utf-8")

    if not output_contract.strip():
        raise ValueError("Empty output contract")

    system_prompt = (
        base_prompt + "\n\n" + output_contract
    )

    payload = {
        "model": config["model"],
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
        "format": load_schema(),
        "stream": False,
        "keep_alive": "10m",
        "options": config["options"]
    }

    start = time.perf_counter()

    response = api_request("/api/chat", payload)

    elapsed = time.perf_counter() - start

    return response, elapsed
