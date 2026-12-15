import json
import hashlib
from pathlib import Path
from collections import Counter

# Locate the project folder
ROOT = Path(__file__).resolve().parents[1]

# Locate the audited dataset manifest
MANIFEST_PATH = ROOT / "data/week4_pdf_pages/manifest.json"

# Read the manifest
with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
    manifest = json.load(file)

# Locate the audited text file
DATA_PATH = ROOT / manifest["prepared_output"]

# Verify the dataset hash
actual_hash = hashlib.sha256(DATA_PATH.read_bytes()).hexdigest()
expected_hash = manifest["prepared_sha256"]

if actual_hash != expected_hash:
    raise ValueError("Dataset hash does not match!")

# Load the text passages
with open(DATA_PATH, "r", encoding="utf-8") as file:
    passages = [
        json.loads(line)
        for line in file
        if line.strip()
    ]

if len(passages) != manifest["page_records"]:
    raise ValueError("Passage count does not match!")

# Display dataset information
print("=== ACADEMICMATE DATASET ===")
print("Hash verification: PASS")
print("Total passages:", len(passages))

# Count passages for each source
source_counts = Counter(
    passage["source"] for passage in passages
)

print("\n=== DOCUMENT SOURCES ===")

for source, count in source_counts.items():
    print(f"{source}: {count} passages")

print("\nDataset loaded successfully!")