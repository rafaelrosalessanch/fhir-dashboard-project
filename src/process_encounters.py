import json
import pandas as pd
import os

INPUT_FILE = "data_raw/encounters.json"
OUTPUT_FILE = "data_processed/encounters.csv"

os.makedirs("data_processed", exist_ok=True)

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

rows = []

for entry in data.get("entry", []):
    resource = entry.get("resource", {})

    subject_ref = None
    if resource.get("subject"):
        subject_ref = resource["subject"].get("reference")

    encounter_class = None
    if resource.get("class"):
        encounter_class = resource["class"].get("code")

    period_start = None
    period_end = None
    if resource.get("period"):
        period_start = resource["period"].get("start")
        period_end = resource["period"].get("end")

    rows.append({
        "encounter_id": resource.get("id"),
        "patient_reference": subject_ref,
        "status": resource.get("status"),
        "encounter_class": encounter_class,
        "start": period_start,
        "end": period_end
    })

df = pd.DataFrame(rows)
df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
print(f"Guardado: {OUTPUT_FILE}")
