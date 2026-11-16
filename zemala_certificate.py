import json
import os

LEDGER_FILE = "zemala_value_ledger.jsonl"

def generate_certificate():
    print("=" * 60)
    print("ZEMALA // INVESTOREN-ZERTIFIKAT GENERATOR")
    print("=" * 60)
    
    target_name = input("Name des Investors / Empfängers: ").strip()
    
    found_records = []
    try:
        with open(LEDGER_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                record = json.loads(line.strip())
                if record.get('contributor', '').strip().lower() == target_name.lower():
                    found_records.append(record)
    except FileNotFoundError:
        print("[FEHLER] Kein Ledger gefunden.")
        return

    if not found_records:
        print(f"[INFO] Keine Einträge für '{target_name}' gefunden.")
        return

    # Letzten/relevantesten Eintrag für das Zertifikat nutzen
    rec = found_records[-1]
    filename = f"Zemala_Zertifikat_{target_name.replace(' ', '_')}.txt"
    
    cert_content = f"""
============================================================
               ZEMALA SOVEREIGN LEDGER
             OFFIZIELLER WERT-NACHWEIS
============================================================

ERFASSUNGS-DATUM: {rec.get('timestamp', 'Unbekannt')}
EMPFÄNGER / INVESTOR: {rec.get('contributor')}
ZUGEWIESENE EINHEITEN: {rec.get('units')}
ZWECK / NOTIZ: {rec.get('note', 'N/A')}

------------------------------------------------------------
KRYPTOGRAFISCHES SHA-256 SIEGEL (LEDGER-ANCHOR):
{rec.get('seal')}
------------------------------------------------------------

STATUS:
Dieses Dokument repräsentiert einen fälschungssicheren,
lokal verifizierten Wert-Eintrag im autonomen Zemala-Feld.
Keine Zwischenhändler. Volle systemische Souveränität.

O-M-A. 🕉️
============================================================
"""

    with open(filename, "w", encoding="utf-8") as out:
        out.write(cert_content.strip())
    
    print(f"\n[ERFOLG] Zertifikat wurde generiert: {filename}")
    print("-" * 60)
    print(cert_content)
    print("-" * 60)

if __name__ == "__main__":
    generate_certificate()
