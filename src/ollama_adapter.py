
import json
import time
from urllib.request import Request, build_opener, ProxyHandler

API_URL = "http://127.0.0.1:11434"

OPTIONS = {
    "temperature": 0,
    "num_ctx": 4096,
    "num_predict": 128,
    "seed": 42
}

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
