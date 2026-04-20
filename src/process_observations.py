import json
import pandas as pd
import os

INPUT_FILE = "data_raw/observations.json"
OUTPUT_FILE = "data_processed/observations.csv"

os.makedirs("data_processed", exist_ok=True)

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

rows = []

for entry in data.get("entry", []):
    resource = entry.get("resource", {})

    subject_ref = None
    if resource.get("subject"):
        subject_ref = resource["subject"].get("reference")

    code_text = None
    if resource.get("code"):
        code_text = resource["code"].get("text")

    value = None
    unit = None
    if resource.get("valueQuantity"):
        value = resource["valueQuantity"].get("value")
        unit = resource["valueQuantity"].get("unit")

    rows.append({
        "observation_id": resource.get("id"),
        "patient_reference": subject_ref,
        "observation_type": code_text,
        "value": value,
        "unit": unit,
        "effective_datetime": resource.get("effectiveDateTime"),
        "status": resource.get("status")
    })

df = pd.DataFrame(rows)
df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
print(f"Guardado: {OUTPUT_FILE}")
