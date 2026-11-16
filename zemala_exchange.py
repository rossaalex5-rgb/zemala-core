import json
import hashlib
import datetime

LEDGER_FILE = "zemala_value_ledger.jsonl"
EXCHANGE_RATE = 1000.0  # Beispiel: 1 Euro = 1000 Zemala-Einheiten (kannst du beliebig anpassen)

def compute_seal(record_data):
    string_to_hash = json.dumps(record_data, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(string_to_hash.encode('utf-8')).hexdigest()

def fiat_exchange():
    print("=" * 60)
    print("ZEMALA // FIAT-TO-UNIT TAUSCH (DIREKT-INVESTITION)")
    print("=" * 60)
    
    investor = input("Name des Investors: ").strip()
    if not investor:
        print("[FEHLER] Name darf nicht leer sein.")
        return
        
    raw_euros = input("Eingebrachter Euro-Betrag (€): ").strip().replace(',', '.')
    try:
        euros = float(raw_euros)
    except ValueError:
        print("[FEHLER] Ungültiger Euro-Betrag.")
        return
        
    if euros <= 0:
        print("[FEHLER] Betrag muss größer als 0 sein.")
        return
        
    # Einheiten basierend auf dem Kurs berechnen
    units = euros * EXCHANGE_RATE
    
    note = f"Direktkauf gegen {euros} EUR (Wechselkurs: 1: {EXCHANGE_RATE})"
    timestamp = datetime.datetime.now().isoformat()
    
    record = {
        "timestamp": timestamp,
        "contributor": investor,
        "units": units,
        "note": note
    }
    record["seal"] = compute_seal(record)
    
    with open(LEDGER_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
        
    print("\n[ERFOLG] Investition im Ledger versiegelt!")
    print(f"Investor: {investor}")
    print(f"Euros:    {euros} €")
    print(f"Einheiten: +{units}")
    print(f"Siegel:   {record['seal']}")
    print("=" * 60)

if __name__ == "__main__":
    fiat_exchange()
