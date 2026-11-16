import json
from collections import defaultdict

LEDGER_FILE = "zemala_value_ledger.jsonl"

def show_balance():
    print("=" * 50)
    print("ZEMALA-LEDGER // GESAMT-SALDEN (VEREINHEITLICHT)")
    print("=" * 50)
    balances = defaultdict(float)
    display_names = {}
    
    try:
        with open(LEDGER_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    record = json.loads(line.strip())
                    contributor_raw = record.get('contributor', '').strip()
                    
                    if not contributor_raw:
                        continue
                        
                    # Key für case-insensitive Gruppierung, Name für die Anzeige merken
                    key = contributor_raw.lower()
                    if key not in display_names:
                        display_names[key] = contributor_raw
                        
                    raw_units = str(record.get('units', '0')).strip().replace(',', '.')
                    units = float(raw_units)
                except Exception:
                    units = 0.0
                
                balances[key] += units
        
        for key, total in balances.items():
            if total != 0:
                name = display_names[key]
                print(f"Empfänger: {name}")
                print(f"Summe:     {total}")
                print("-" * 50)
    except FileNotFoundError:
        print("[INFO] Noch kein Ledger vorhanden.")

if __name__ == "__main__":
    show_balance()
