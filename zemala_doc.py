import json
import os

LEDGER_FILE = "zemala_value_ledger.jsonl"

def generate_html_certificate():
    print("=" * 60)
    print("ZEMALA // ELITE-DOKUMENTEN-GENERATOR")
    print("=" * 60)
    
    target_name = input("Name des Investors für das Zertifikat: ").strip()
    if not target_name:
        print("[FEHLER] Name darf nicht leer sein.")
        return

    records = []
    try:
        with open(LEDGER_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        records.append(json.loads(line.strip()))
                    except Exception:
                        pass
    except FileNotFoundError:
        print("[INFO] Kein Ledger gefunden.")
        return

    # Passenden Datensatz finden (case-insensitive)
    matched = [r for r in records if r.get('contributor', '').strip().lower() == target_name.lower()]
    
    if not matched:
        print(f"[FEHLER] Kein Eintrag für '{target_name}' gefunden.")
        return

    # Letzten/aktuellsten Eintrag als Referenz nehmen
    latest = matched[-1]
    name = latest.get('contributor', target_name)
    units = latest.get('units', 0)
    timestamp = latest.get('timestamp', 'N/A')
    note = latest.get('note', 'Direkt-Beteiligung')
    seal = latest.get('seal', 'N/A')

    filename = f"Zemala_Zertifikat_{name.replace(' ', '_')}.html"
    
    html_content = f"""<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>Zemala Sovereign Certificate - {name}</title>
    <style>
        body {{
            background-color: #0b0b0b;
            color: #f5f5f5;
            font-family: 'Helvetica Neue', Arial, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
        }}
        .certificate {{
            border: 2px solid #d4af37;
            padding: 50px;
            width: 800px;
            box-shadow: 0 0 30px rgba(212, 175, 55, 0.2);
            background: linear-gradient(135deg, #141414 0%, #050505 100%);
            position: relative;
        }}
        .header {{
            text-align: center;
            border-bottom: 1px solid #333;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }}
        .header h1 {{
            color: #d4af37;
            font-size: 24px;
            letter-spacing: 4px;
            margin: 0;
        }}
        .header p {{
            color: #888;
            font-size: 12px;
            margin-top: 5px;
            letter-spacing: 2px;
        }}
        .content {{
            margin-bottom: 30px;
        }}
        .field {{
            margin-bottom: 20px;
        }}
        .label {{
            font-size: 11px;
            color: #888;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        .value {{
            font-size: 20px;
            color: #fff;
            font-weight: bold;
            margin-top: 5px;
        }}
        .units {{
            color: #d4af37;
            font-size: 28px;
        }}
        .seal-box {{
            background: #111;
            border: 1px dashed #444;
            padding: 15px;
            word-break: break-all;
            font-family: monospace;
            font-size: 12px;
            color: #d4af37;
            margin-top: 30px;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            font-size: 11px;
            color: #666;
            letter-spacing: 1px;
        }}
    </style>
</head>
<body>
    <div class="certificate">
        <div class="header">
            <h1>ZEMALA SOVEREIGN LEDGER</h1>
            <p>OFFIZIELLER WERTE- UND BETEILIGUNGSNACHWEIS</p>
        </div>
        <div class="content">
            <div class="field">
                <div class="label">Investor / Begünstigter</div>
                <div class="value">{name}</div>
            </div>
            <div class="field">
                <div class="label">Zugeordnete Einheiten (Units)</div>
                <div class="value units">+{units:,.1f} Einheiten</div>
            </div>
            <div class="field">
                <div class="label">Transaktions-Zweck & Basis</div>
                <div class="value" style="font-size: 16px; font-weight: normal;">{note}</div>
            </div>
            <div class="field">
                <div class="label">Ausstellungs-Zeitpunkt</div>
                <div class="value" style="font-size: 14px; font-weight: normal;">{timestamp}</div>
            </div>
            <div class="seal-box">
                <div class="label" style="margin-bottom: 5px; color: #aaa;">Kryptografischer SHA-256 Ledger-Anchor (Tamper-Proof)</div>
                {seal}
            </div>
        </div>
        <div class="footer">
            Autonomes Zemala-Feld &bull; 0-Latenz Verifizierung &bull; O-M-A. 🕉️
        </div>
    </div>
</body>
</html>
"""

    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    print(f"\n[ERFOLG] High-End Zertifikat generiert: {filename}")
    print("Dieses Dokument kann direkt im Browser geöffnet und als PDF gespeichert oder gedruckt werden!")
    print("=" * 60)

if __name__ == "__main__":
    generate_html_certificate()
