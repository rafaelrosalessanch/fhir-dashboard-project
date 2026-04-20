import json
import pandas as pd
import os

INPUT_FILE = "data_raw/patients.json"
OUTPUT_FILE = "data_processed/patients.csv"

os.makedirs("data_processed", exist_ok=True)

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

rows = []

for entry in data.get("entry", []):
    resource = entry.get("resource", {})
    name_list = resource.get("name", [])
    first_name = None
    last_name = None

    if name_list:
        first_name = " ".join(name_list[0].get("given", [])) if name_list[0].get("given") else None
        last_name = name_list[0].get("family")

    rows.append({
        "patient_id": resource.get("id"),
        "first_name": first_name,
        "last_name": last_name,
        "gender": resource.get("gender"),
        "birth_date": resource.get("birthDate")
    })

df = pd.DataFrame(rows)
df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
print(f"Guardado: {OUTPUT_FILE}")
