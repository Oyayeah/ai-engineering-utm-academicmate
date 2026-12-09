"""Usage: python week5_model_selection.py SERVER_EXE A.gguf B.gguf
Uses Python standard library and llama.cpp b7400. Private files stay local.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "evaluation/week5_private_eval.json"
SYSTEM = ("You are AcademicMate. Use only the supplied evidence. Answer briefly and cite "
          "the supporting file ID and page or screenshot. Today is 9 December 2026 in Malaysia. "
          "When the deadline is missing or unclear, ask for clarification and hold the reminder. "
          "Never schedule a past deadline.")
BASE = "http://127.0.0.1:18765"
HASHES = ["74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db",
          "48ab3034d0dd401fbc721eb1df3217902fee7dab9078992d66431f09b7750201"]

def reply(question):
    body = dict(messages=[dict(role="system", content=SYSTEM), dict(role="user", content=question)],
                temperature=0, seed=42, max_tokens=96, cache_prompt=False)
    request = urllib.request.Request(BASE + "/v1/chat/completions", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.load(response)["choices"][0]["message"]["content"]

def run(server, model, label, items):
    args = [server, "-m", model, "--host", "127.0.0.1", "--port", "18765",
            "-t", "4", "-ngl", "0", "-c", "2048", "-np", "1"]
    process = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(120):
            if process.poll() is not None:
                raise RuntimeError("Server stopped during startup")
            try:
                with urllib.request.urlopen(BASE + "/health", timeout=1):
                    break
            except OSError:
                time.sleep(0.5)
        reply("Reply with OK.")
        rows = []
        for item in items:
            start = time.perf_counter()
            try:
                answer = reply(item["context"] + "\nQuestion: " + item["question"])
                error = ""
            except (OSError, KeyError, ValueError) as exc:
                answer, error = "", type(exc).__name__
            rows.append(dict(id=item["id"], answer=answer, error=error,
                             seconds=round(time.perf_counter()-start, 3)))
        destination = ROOT / "evaluation/private" / (label + ".json")
        destination.parent.mkdir(exist_ok=True)
        destination.write_text(json.dumps(rows, indent=2), encoding="utf8")
    finally:
        process.terminate()
        process.wait()

if __name__ == "__main__":
    server, a, b = sys.argv[1:]
    items = json.loads(SPEC.read_text(encoding="utf8"))["items"]
    for label, path, digest in zip("AB", [a,b], HASHES):
        with open(path, "rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError("Model hash mismatch")
        run(server, path, label, items)
