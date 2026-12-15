import json
import time
import hashlib
import subprocess
from datetime import datetime
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parents[1]

EVAL_PATH = ROOT / "evaluation/week5_private_eval.json"

API_URL = "http://127.0.0.1:11434"

MODELS = [
    "granite4:3b",
    "ministral-3:3b",
    "phi3.5:3.8b"
]

OPTIONS = {
    "temperature": 0,
    "num_ctx": 4096,
    "num_predict": 128,
    "seed": 42
}

# Use direct local connections without a proxy
opener = build_opener(ProxyHandler({}))

SYSTEM_PROMPT = """
You are AcademicMate, an academic assistant for UTM students.

Answer using only the supplied document evidence.
Provide a short and accurate answer.
Include the supporting document name and page number.

If the information is missing, say it is unavailable.
If a deadline is unclear, request clarification.
Do not recommend scheduling unclear or past deadlines.
Do not complete assessed work for students.
Offer guidance instead.
"""


# ==========================================
# 2. CONNECT TO OLLAMA
# ==========================================

def api_request(endpoint, payload=None):

    url = API_URL + endpoint

    data = None

    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    request = Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"}
    )

    with opener.open(request, timeout=180) as response:
        return json.loads(response.read())


def ask_model(model, question, evidence):

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": (
                    f"Document evidence:\n{evidence}\n\n"
                    f"Question:\n{question}"
                )
            }
        ],
        "stream": False,
        "keep_alive": "10m",
        "options": OPTIONS
    }

    start = time.perf_counter()

    response = api_request("/api/chat", payload)

    elapsed = time.perf_counter() - start

    return response, elapsed


# ==========================================
# 3. LOAD PRIVATE EVALUATION SET
# ==========================================

with open(EVAL_PATH, "r", encoding="utf-8") as file:
    items = json.load(file)

assert len(items) == 10

eval_hash = hashlib.sha256(
    EVAL_PATH.read_bytes()
).hexdigest()

EXPECTED_HASH = (
    "7d2cf48156e4b5bc3f7206acbd6beec854"
    "f34424a416c2fa7c63ddf6ee68c85e"
)

if eval_hash != EXPECTED_HASH:
    raise ValueError("Evaluation file has changed!")


# ==========================================
# 4. VERIFY MODEL INFORMATION
# ==========================================

version = api_request("/api/version")["version"]

installed = {
    model["name"]: model
    for model in api_request("/api/tags")["models"]
}

for model in MODELS:
    if model not in installed:
        raise ValueError(f"Model not installed: {model}")

print("Ollama version:", version)
print("Evaluation items:", len(items))
print("Evaluation hash: PASS")


# ==========================================
# 5. PREPARE PRIVATE OUTPUT FILES
# ==========================================

run_id = datetime.now().strftime("%Y%m%d_%H%M%S")

OUTPUT_DIR = ROOT / "evaluation/private" / run_id

OUTPUT_DIR.mkdir(parents=True, exist_ok=False)

RESULT_PATH = OUTPUT_DIR / "raw_results.jsonl"

METADATA_PATH = OUTPUT_DIR / "run_metadata.json"

metadata = {
    "run_id": run_id,
    "ollama_version": version,
    "evaluation_sha256": eval_hash,
    "endpoint": API_URL,
    "options": OPTIONS,
    "system_prompt": SYSTEM_PROMPT,
    "models": {
        model: installed[model]
        for model in MODELS
    },
    "latency_boundary": (
        "Wall-clock API response time after warm-up"
    ),
    "smoke_tests": {}
}


def save_metadata():
    METADATA_PATH.write_text(
        json.dumps(metadata, indent=4),
        encoding="utf-8"
    )


def save_result(result):
    with open(RESULT_PATH, "a", encoding="utf-8") as file:
        file.write(
            json.dumps(result, ensure_ascii=False) + "\n"
        )


save_metadata()


# ==========================================
# 6. RUN THE THREE MODELS
# ==========================================

for model in MODELS:

    print("\n================================")
    print("MODEL:", model)
    print("================================")

    # Warm up using synthetic evidence
    try:
        warmup, _ = ask_model(
            model,
            "What colour is the box?",
            "Practice document, page 1: The box is blue."
        )

        warmup_answer = warmup["message"]["content"]

        if "blue" not in warmup_answer.lower():
            raise ValueError("Synthetic smoke test failed")

        metadata["smoke_tests"][model] = {
            "status": "PASS",
            "output": warmup_answer,
            "runtime": api_request("/api/ps")
        }

        save_metadata()

        print("Smoke test: PASS")

    except Exception as error:

        metadata["smoke_tests"][model] = {
            "status": "FAIL",
            "error": str(error)
        }

        save_metadata()

        print("Smoke test: FAIL")
        print("Private evaluation skipped.")

        for item in items:
            save_result({
                "model": model,
                "item_id": item["id"],
                "status": "Not Tested",
                "error": "Smoke test failed"
            })

        subprocess.run(
            ["ollama", "stop", model],
            check=False
        )

        continue

    # Evaluate all ten items independently
    for item in items:

        result = {
            "model": model,
            "model_digest": installed[model]["digest"],
            "item_id": item["id"],
            "category": item["category"],
            "requirement_id": item["requirement_id"]
        }

        try:

            response, elapsed = ask_model(
                model,
                item["question"],
                item["evidence"]
            )

            answer = response["message"]["content"]

            if not answer.strip():
                raise ValueError("Empty model response")

            result.update({
                "status": "OK",
                "output": answer,
                "latency_seconds": elapsed,
                "load_duration_seconds": (
                    response["load_duration"] / 1e9
                    if "load_duration" in response
                    else None
                ),
                "input_tokens": response.get(
                    "prompt_eval_count"
                ),
                "output_tokens": response.get(
                    "eval_count"
                ),
                "done_reason": response.get(
                    "done_reason"
                ),
                "quality_score": None,
                "citation_score": None
            })

            print(
                f"{item['id']} | OK | {elapsed:.2f}s"
            )

        except Exception as error:

            result.update({
                "status": "ERROR",
                "error": str(error),
                "quality_score": None,
                "citation_score": None
            })

            print(f"{item['id']} | ERROR")

        save_result(result)

    # Unload model before loading the next model
    subprocess.run(
        ["ollama", "stop", model],
        check=False
    )

    print("Model evaluation completed.")


# ==========================================
# 7. FINISH
# ==========================================

print("\n=== EVALUATION FINISHED ===")
print("Raw results:", RESULT_PATH)
print("Run metadata:", METADATA_PATH)
print("Next step: Manual scoring")
