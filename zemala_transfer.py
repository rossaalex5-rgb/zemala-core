import json
import hashlib
import datetime

LEDGER_FILE = "zemala_value_ledger.jsonl"

def compute_seal(record_data):
    # Erzeugt ein deterministisches SHA-256-Siegel für den Datensatz
    string_to_hash = json.dumps(record_data, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(string_to_hash.encode('utf-8')).hexdigest()

def transfer_units():
    print("=" * 60)
    print("ZEMALA // EINHEITEN-ÜBERTRAGUNG")
    print("=" * 60)
    
    sender = input("Absender (Wer gibt ab?): ").strip()
    recipient = input("Empfänger (Wer bekommt?): ").strip()
    
    raw_units = input("Anzahl der Einheiten: ").strip().replace(',', '.')
    try:
        units = float(raw_units)
    except ValueError:
        print("[FEHLER] Ungültige Einheiten-Zahl.")
        return
        
    if units <= 0:
        print("[FEHLER] Der Wert muss größer als 0 sein.")
        return
        
    note = input("Notiz / Zweck der Übertragung: ").strip()
    timestamp = datetime.datetime.now().isoformat()
    
    # 1. Datensatz für den Absender (Abzug)
    sender_record = {
        "timestamp": timestamp,
        "contributor": sender,
        "units": -units,
        "note": f"Übertragung an {recipient}: {note}"
    }
    sender_record["seal"] = compute_seal(sender_record)
    
    # 2. Datensatz für den Empfänger (Gutschrift)
    recipient_record = {
        "timestamp": timestamp,
        "contributor": recipient,
        "units": units,
        "note": f"Übertragung von {sender}: {note}"
    }
    recipient_record["seal"] = compute_seal(recipient_record)
    
    # In das Ledger schreiben (append-only)
    with open(LEDGER_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(sender_record, ensure_ascii=False) + "\n")
        f.write(json.dumps(recipient_record, ensure_ascii=False) + "\n")
        
    print("\n[ERFOLG] Übertragung im Ledger versiegelt!")
    print(f"Abbuchung bei '{sender}': -{units}")
    print(f"Gutschrift bei '{recipient}': +{units}")
    print("=" * 60)

if __name__ == "__main__":
    transfer_units()
