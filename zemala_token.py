import hashlib
import json
from datetime import datetime

LEDGER_FILE = "zemala_value_ledger.jsonl"

def issue_token(contributor, units, note=""):
    timestamp = datetime.now().isoformat()
    payload = {
        "contributor": contributor,
        "units": units,
        "note": note,
        "timestamp": timestamp
    }
    
    payload_string = json.dumps(payload, sort_keys=True)
    seal = hashlib.sha256(payload_string.encode()).hexdigest()
    
    record = {**payload, "seal": seal}
    
    with open(LEDGER_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
        
    print("[ZEMALA-LEDGER] Erfolgreich gesichert!")
    print(f"Empfänger: {contributor} | Einheiten: {units}")
    print(f"Siegel: {seal}")
    print("-" * 50)

if __name__ == "__main__":
    name = input("Name des Teilnehmers / Empfängers: ")
    amount = input("Wert-Einheiten: ")
    description = input("Notiz / Zweck: ")
    issue_token(name, amount, description)
