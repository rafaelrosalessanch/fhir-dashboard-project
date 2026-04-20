import requests
import json
import os

BASE_URL = "https://launch.smarthealthit.org/v/r4/fhir"
OUTPUT_DIR = "data_raw"

os.makedirs(OUTPUT_DIR, exist_ok=True)

def save_bundle(entries, output_file):
    final_data = {
        "resourceType": "Bundle",
        "type": "searchset",
        "entry": entries
    }
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(final_data, f, indent=2, ensure_ascii=False)

def fetch_patients(count=200):
    url = f"{BASE_URL}/Patient?_count={count}"
    entries = []
    
    while url and len(entries) < count:
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            page_entries = data.get("entry", [])
            if not page_entries:
                break
                
            entries.extend(page_entries)
            
            if len(entries) >= count:
                entries = entries[:count]
                break
                
            next_link = next((link["url"] for link in data.get("link", []) if link["relation"] == "next"), None)
            url = next_link
        except Exception as e:
            print(f"Error en {url}: {e}")
            break

    output_file = os.path.join(OUTPUT_DIR, "patients.json")
    save_bundle(entries, output_file)
    print(f"Guardado: {output_file} con {len(entries)} registros.")
    
    # Extraer patient IDs
    patient_ids = []
    for entry in entries:
        resource = entry.get("resource", {})
        if resource.get("id"):
            patient_ids.append(resource.get("id"))
    return patient_ids

def fetch_related(resource_type, patient_ids):
    entries = []
    chunk_size = 20
    # Process in chunks of 20 patients
    for i in range(0, len(patient_ids), chunk_size):
        chunk = patient_ids[i:i+chunk_size]
        subject_param = ",".join([f"Patient/{pid}" for pid in chunk])
        url = f"{BASE_URL}/{resource_type}?subject={subject_param}"
        
        while url:
            try:
                response = requests.get(url, timeout=30)
                response.raise_for_status()
                data = response.json()
                page_entries = data.get("entry", [])
                if page_entries:
                    entries.extend(page_entries)
                next_link = next((link["url"] for link in data.get("link", []) if link["relation"] == "next"), None)
                url = next_link
            except Exception as e:
                print(f"Error en {url}: {e}")
                break

    output_file = os.path.join(OUTPUT_DIR, f"{resource_type.lower()}s.json")
    save_bundle(entries, output_file)
    print(f"Guardado: {output_file} con {len(entries)} registros relacionados a los pacientes.")

if __name__ == "__main__":
    print("Descargando pacientes...")
    p_ids = fetch_patients(200)
    
    if p_ids:
        print("Descargando Observations de estos pacientes...")
        fetch_related("Observation", p_ids)
        
        print("Descargando Encounters de estos pacientes...")
        fetch_related("Encounter", p_ids)
    else:
        print("No se extrajeron pacientes.")
