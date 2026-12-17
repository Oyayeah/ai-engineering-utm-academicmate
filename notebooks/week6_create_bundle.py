
import json
import csv
import hashlib
import sys
import platform

from datetime import datetime
from pathlib import Path

from src.ollama_adapter import api_request, OPTIONS
from src.context_policy import load_policy

ROOT = Path(__file__).resolve().parents[1]

config = json.loads(
    (ROOT / "config/integration_configs_v1.json")
    .read_text(encoding="utf-8")
)

policy = load_policy()

assert config["selected_configuration"] == "V1"

# Verify installed model.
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

runtime_version = api_request(
    "/api/version"
)["version"]

# Read final integration evidence.
with (
    ROOT / "evaluation/week6_integration_results.csv"
).open(encoding="utf-8") as file:

    rows = list(csv.DictReader(file))

assert len(rows) == 17


def sha256(relative_path):

    path = ROOT / relative_path

    assert path.is_file(), (
        f"Missing required file: {relative_path}"
    )

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def recorded_version(field):

    values = {row[field] for row in rows}

    assert len(values) == 1
    assert "" not in values

    return values.pop()


# Actual implementation and evidence files.
files = [
    "src/ai_service.py",
    "src/guarded_service.py",
    "src/context_policy.py",
    "src/guardrails.py",
    "src/structured_adapter.py",
    "src/output_validation.py",
    "src/ollama_adapter.py",
    "src/prompt_integration.py",

    "config/integration_configs_v1.json",
    "config/context_policy_v1.json",
    "config/output_schema_v1.json",
    "config/security_test_fixtures_v1.json",

    "prompts/prompt_v1.txt",
    "prompts/prompt_v2.txt",
    "prompts/prompt_v3.txt",
    "prompts/output_contract_v1_1.txt",

    "notebooks/week6_run_comparison.py",
    "notebooks/week6_run_security.py",
    "notebooks/week6_run_integration.py",
    "notebooks/week6_score_integration.py",
    "notebooks/week6_export_integration.py",
    "notebooks/week6_test_ai_service.py",
    "notebooks/week6_create_bundle.py",

    "evaluation/week6_prompt_context_comparison.csv",
    "evaluation/week6_security_tests.csv",
    "evaluation/week6_integration_results.csv",

    "docs/week2_requirements.md",
    "docs/week2_evaluation_criteria.md",
    "docs/week5_model_selection_decision_record.md",
    "data/week4_pdf_pages/manifest.json"
]

file_hashes = {
    path: sha256(path)
    for path in files
}

owner = input("Project owner name: ").strip()

assert owner

bundle = {
    "bundle_id": "academicmate-integration-v1",
    "bundle_version": "1.0",
    "project": "AcademicMate",
    "owner": owner,
    "created_at": datetime.now().astimezone().isoformat(),

    "decision_status": "PROVISIONAL",

    "change_reason": (
        "Integrate the selected model with structured "
        "validation, guardrails and reusable service."
    ),

    "model": {
        "id": config["model"],
        "digest": installed["digest"],
        "access": "Local",
        "runtime": "Ollama",
        "runtime_version": runtime_version,
        "endpoint": "http://127.0.0.1:11434",
        "options": OPTIONS,
        "msdr": (
            "docs/week5_model_selection_decision_record.md"
        )
    },

    "configuration": {
        "selected": "V1",
        "version": "1.0",
        "inventory": (
            "config/integration_configs_v1.json"
        ),
        "prompt": "prompts/prompt_v1.txt",
        "output_contract": (
            "prompts/output_contract_v1_1.txt"
        )
    },

    "versions": {
        "context_policy": policy["version"],
        "schema": recorded_version("schema_version"),
        "guardrails": recorded_version("guardrail_version"),
        "adapter": recorded_version("adapter_version"),
        "service": recorded_version("service_version"),
        "integration": recorded_version(
            "integration_version"
        )
    },

    "data": {
        "quality_gate": "GO WITH CONDITIONS",
        "scope": "Local text-based integration testing",
        "audited_manifest": (
            "data/week4_pdf_pages/manifest.json"
        ),
        "private_evaluation_sha256": (
            policy["approved_eval_sha256"]
        ),
        "rubric": "docs/week2_evaluation_criteria.md",
        "security_fixture_version": "1.0",
        "security_specification": (
            "notebooks/week6_run_security.py"
        ),
        "security_fixture": (
            "config/security_test_fixtures_v1.json"
        ),
        "privacy_review": (
            "Required: external chat scoring assistance "
            "was inconsistent with the local-only gate."
        )
    },

    "evaluation": {
        "run_id": rows[0]["run_id"],
        "planned": 17,
        "attempted": 17,
        "executed": 16,
        "technical_errors": 1,
        "baseline_quality": "5/10",
        "baseline_scored_quality": "5/9",
        "security_passed": "7/7",
        "violation_rate": "0/4",
        "false_refusal_rate": "0/3",
        "leakage_rate": "0/7",
        "median_inference_seconds": 7.31,
        "p90_inference_seconds": 10.93,
        "inference_samples": 8,
        "median_service_seconds": 6.64,
        "p90_service_seconds": 10.23,
        "service_samples": 9,
        "comparison_csv": (
            "evaluation/week6_prompt_context_comparison.csv"
        ),
        "security_csv": (
            "evaluation/week6_security_tests.csv"
        ),
        "integration_csv": (
            "evaluation/week6_integration_results.csv"
        )
    },

    "integration": {
        "entry_point": (
            "src.ai_service.integrated_service"
        ),
        "implementation": "src/ai_service.py",
        "runner": (
            "notebooks/week6_run_integration.py"
        ),
        "report": "docs/week6_integration_report.md",
        "python_version": platform.python_version(),
        "platform": platform.system(),
        "dependencies": [
            "Python standard library",
            f"Ollama {runtime_version}"
        ],
        "hash_algorithm": "SHA-256",
        "hash_boundary": (
            "Current files at bundle creation; "
            "not a historical execution snapshot."
        ),
        "file_hashes": file_hashes
    },

    "limitations": [
        "Task quality below target.",
        "Output token limit failure.",
        "Generic review responses.",
        "Possible guardrail overblocking.",
        "Preliminary latency above target.",
        "Limited synthetic security coverage.",
        "No full end-to-end validation.",
        "Privacy gate requires supervisor review."
    ]
}

output = ROOT / "config/integration_bundle_v1.json"

# Avoid silently overwriting an existing bundle.
with output.open("x", encoding="utf-8") as file:

    json.dump(bundle, file, indent=2)

print("\n=== C3 INTEGRATION BUNDLE ===")
print("Bundle:", bundle["bundle_id"])
print("Version:", bundle["bundle_version"])
print("Model:", bundle["model"]["id"])
print("Runtime:", runtime_version)
print("Configuration: V1")
print("Decision: PROVISIONAL")
print("Files hashed:", len(file_hashes))
print("Bundle saved:", output)
