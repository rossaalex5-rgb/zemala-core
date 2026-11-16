#!/usr/bin/env python3
import time, json, os, hashlib, sys

LEDGER = "./zemala_ledger.jsonl"
GENESIS = "65e62b4ec449"

def init_ledger():
    if not os.path.exists(LEDGER):
        with open(LEDGER, "w") as f:
            f.write(json.dumps({"event": "GENESIS", "sha256": GENESIS}) + "\n")

def hygiene_takt():
    init_ledger()
    with open(LEDGER, "r") as f:
        lines = f.readlines()
        last_entry = json.loads(lines[-1].strip())
        last_hash = last_entry.get("sha256")
        takt = len(lines)
    
    dateien = [f for f in os.listdir(".") if os.path.isfile(f) and not f.startswith(".")]
    anzahl = len(dateien)
    gesamt_groesse = sum(os.path.getsize(f) for f in dateien)
    
    status = f"Files:{anzahl}|Bytes:{gesamt_groesse}"
    raw = f"{last_hash}:{takt}:{status}"
    new_sha = hashlib.sha256(raw.encode()).hexdigest()
    
    with open(LEDGER, "a") as f:
        f.write(json.dumps({"takt_nr": takt, "status": status, "sha256": new_sha}) + "\n")
    print(f"[TAKT {takt}] Offline-Scan: {anzahl} Dateien erfasst. SHA: {new_sha[:8]}...")

def verify():
    init_ledger()
    with open(LEDGER, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
    
    curr_hash = GENESIS
    for line in lines:
        d = json.loads(line)
        if "event" in d: continue
        
        raw = f"{curr_hash}:{d['takt_nr']}:{d['status']}"
        calc = hashlib.sha256(raw.encode()).hexdigest()
        
        if calc != d['sha256']:
            print(f"!!! INKOHÄRENZ BEI TAKT {d['takt_nr']} !!!")
            return
        curr_hash = d['sha256']
    print("[SYSTEM] Alle Offline-Takte mathematisch verifiziert. Kohärent. O-M-A. 🕉️")

def search_pattern(query):
    print(f"[SUCHE] Durchsuche Workspace nach Muster: '{query}'...")
    treffer_gesamt = 0
    dateien = [f for f in os.listdir(".") if os.path.isfile(f) and not f.startswith(".")]
    
    for datei in dateien:
        if datei.endswith((".py", ".jsonl", ".md", ".txt", ".sh")):
            try:
                with open(datei, "r", encoding="utf-8", errors="ignore") as f:
                    for line_num, line in enumerate(f, 1):
                        if query.lower() in line.lower():
                            print(f"  -> {datei} (Zeile {line_num}): {line.strip()}")
                            treffer_gesamt += 1
            except Exception:
                pass
    print(f"[SUCHE BEENDET] {treffer_gesamt} Treffer für '{query}' gefunden. O-M-A. 🕉️")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "verify":
            verify()
        elif cmd == "search" and len(sys.argv) > 2:
            search_pattern(sys.argv[2])
        else:
            print("Nutze: python3 zemala_system.py verify ODER python3 zemala_system.py search \"dein_begriff\"")
    else:
        print("Starte erweiterte Offline-Systemhygiene. (Strg+C zum Stoppen)")
        while True:
            hygiene_takt()
            time.sleep(3.47)
