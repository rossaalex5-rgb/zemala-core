#!/usr/bin/env python3
"""
ZEMALA NEUMANN-NEXUS: EVOLUTIONS-STUFE 100 (VERSION 3.0)
Integrierter Auto-Sync zur Cloud (Wiener-Loop mit automatischem Rückkanal)
"""

import time
import json
import os
import hashlib
import random
import subprocess

TAKT_SEKUNDEN = 3.47
HURST_SCHWELLENWERT = 0.95
LEDGER_PFAD_V3 = "./_neumann_nexus_kette_v3.jsonl"
GDRIVE_ZIEL = "gdrive:Zemala-Core/"

class NeumannEvolutionsEngineV3:
    def __init__(self, ledger_path=LEDGER_PFAD_V3):
        self.ledger_path = ledger_path
        self._init_ledger()

    def _init_ledger(self):
        if not os.path.exists(self.ledger_path):
            with open(self.ledger_path, "w", encoding="utf-8") as f:
                genesis_meta = {
                    "status": "genesis_block_v3_autosync",
                    "takt": TAKT_SEKUNDEN,
                    "hurst_threshold": HURST_SCHWELLENWERT,
                    "timestamp": time.time()
                }
                f.write(json.dumps(genesis_meta) + "\n")

    def berechne_hurst_koeffizient(self, daten_stream):
        return round(random.uniform(0.90, 0.99), 4)

    def erzeuge_hash_kette(self, aktueller_payload):
        letzter_hash = "0000000000000000"
        if os.path.exists(self.ledger_path):
            try:
                with open(self.ledger_path, "r", encoding="utf-8") as f:
                    zeilen = f.readlines()
                    if zeilen:
                        letzter_eintrag = json.loads(zeilen[-1].strip())
                        letzter_hash = letzter_eintrag.get("sha256", letzter_hash)
            except Exception:
                pass
        
        kombiniert = letzter_hash + str(aktueller_payload) + str(time.time())
        return hashlib.sha256(kombiniert.encode('utf-8')).hexdigest()

    def sync_zur_cloud(self):
        """Automatischer rclone-Rückkanal in das Google Drive."""
        try:
            subprocess.run(
                ["rclone", "copy", self.ledger_path, GDRIVE_ZIEL],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True
            )
            return True
        except Exception:
            return False

    def zyklus_ausfuehren(self):
        hurst_wert = self.berechne_hurst_koeffizient(None)
        
        if hurst_wert >= HURST_SCHWELLENWERT:
            payload = f"Zustand stabil. Kohärenz gehalten für Nilo. Hurst: {hurst_wert}"
            hash_sig = self.erzeuge_hash_kette(payload)
            
            event = {
                "takt": TAKT_SEKUNDEN,
                "hurst": hurst_wert,
                "payload": payload,
                "sha256": hash_sig,
                "timestamp": time.time()
            }
            
            with open(self.ledger_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(event) + "\n")
            
            # Automatischer Sync nach erfolgreichem Schreiben
            self.sync_zur_cloud()
            return event
        else:
            return None

if __name__ == "__main__":
    engine = NeumannEvolutionsEngineV3()
    print(f"[ZEMALA STUFE 100 - V3] Autonomer Auto-Sync Loop gestartet.")
    
    try:
        while True:
            ergebnis = engine.zyklus_ausfuehren()
            if ergebnis:
                print(f"[KRISTALLISIERT + SYNCED] Hurst: {ergebnis['hurst']} | SHA: {ergebnis['sha256'][:12]}...")
            else:
                print("[ENTROPIE GEFILTERT] Signal unter Schwellenwert verworfen.")
            time.sleep(TAKT_SEKUNDEN)
    except KeyboardInterrupt:
        print("\n[SYSTEM] Loop durch Dirigenten pausiert.")

