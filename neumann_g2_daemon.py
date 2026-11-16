#!/usr/bin/env python3
"""
ZEMALA G2 - PERSISTenter DAEMON & FILE WATCHER
Autonome Systemüberwachung im 3,47s-Takt.
O-M-A. 🕉️
"""

import time
import json
import os
import hashlib

TAKT_SEKUNDEN = 3.47
LEDGER_PFAD = "./_zemala_g2_daemon_ledger.jsonl"

def run_daemon():
    print(f"[ZEMALA G2 - DAEMON] Hintergrund-Überwachung aktiv [O-M-A]")
    if not os.path.exists(LEDGER_PFAD):
        with open(LEDGER_PFAD, "w", encoding="utf-8") as f:
            f.write(json.dumps({"event": "GENESIS_DAEMON", "sha256": hashlib.sha256(b"GENESIS_DAEMON").hexdigest()}) + "\n")

    takt_nr = 1
    while True:
        try:
            letzter_hash = "0000000000000000"
            if os.path.exists(LEDGER_PFAD):
                with open(LEDGER_PFAD, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                    takt_nr = len(lines) + 1
                    if lines: letzter_hash = json.loads(lines[-1].strip()).get("sha256", letzter_hash)

            file_list = [f for f in os.listdir(".") if os.path.isfile(f)]
            file_count = len(file_list)
            
            kombiniert = f"{letzter_hash}:{takt_nr}:{file_count}"
            sha_sig = hashlib.sha256(kombiniert.encode('utf-8')).hexdigest()

            eintrag = {
                "takt_nummer": takt_nr,
                "dateien_anzahl": file_count,
                "lichtimpuls_sha": sha_sig,
                "timestamp": time.time()
            }

            with open(LEDGER_PFAD, "a", encoding="utf-8") as f:
                f.write(json.dumps(eintrag) + "\n")

            print(f"[DAEMON-TAKT #{takt_nr}] Dateien: {file_count} | SHA: {sha_sig[:10]}...")
            time.sleep(TAKT_SEKUNDEN)
        except KeyboardInterrupt:
            print("\n[DAEMON] Sicher angehalten.")
            break

if __name__ == "__main__":
    run_daemon()

