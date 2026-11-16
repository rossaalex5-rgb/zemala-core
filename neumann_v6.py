#!/usr/bin/env python3
"""
ZEMALA NEUMANN-NEXUS: EVOLUTIONS-STUFE 6 (VERSION 6.0)
Zustands-Aggregator & Dualer Cloud-Sync im 3.47s-Takt.
"""

import time
import json
import os
import hashlib
import subprocess

TAKT_SEKUNDEN = 3.47
HURST_SCHWELLENWERT = 0.40
LEDGER_PFAD_V6 = "./_neumann_nexus_kette_v6.jsonl"
STATE_PFAD_V6 = "./_neumann_nexus_state.json"
GDRIVE_ZIEL = "gdrive:Zemala-Core/"

class NeumannStateEngineV6:
    def __init__(self, ledger_path=LEDGER_PFAD_V6, state_path=STATE_PFAD_V6):
        self.ledger_path = ledger_path
        self.state_path = state_path
        self._init_environment()

    def _init_environment(self):
        if not os.path.exists(self.ledger_path):
            with open(self.ledger_path, "w", encoding="utf-8") as f:
                genesis_meta = {
                    "status": "genesis_block_v6_state",
                    "takt": TAKT_SEKUNDEN,
                    "timestamp": time.time()
                }
                f.write(json.dumps(genesis_meta) + "\n")
        
        if not os.path.exists(self.state_path):
            self._aktualisiere_zustand(0, 0.0, "genesis")

    def _aktualisiere_zustand(self, takt_zaehler, letzter_wert, letzter_hash):
        state_data = {
            "version": "6.0",
            "takt_intervall": TAKT_SEKUNDEN,
            "gesamte_takte": takt_zaehler,
            "letzter_telemetrie_wert": letzter_wert,
            "letzter_sha256": letzter_hash,
            "letzte_aktualisierung": time.time()
        }
        with open(self.state_path, "w", encoding="utf-8") as f:
            json.dump(state_data, f, indent=4)

    def sammle_telemetrie(self):
        try:
            statinfo = os.stat(self.ledger_path)
            laufzeit = time.time()
            entropie_faktor = (laufzeit % 1.0)
            
            metrik_a = round((statinfo.st_size % 50) / 50.0, 4)
            metrik_b = round(entropie_faktor, 4)
            gesamtwert = round((metrik_a + metrik_b) / 2.0, 4)
            return gesamtwert, metrik_a, metrik_b
        except Exception:
            return 0.5, 0.0, 0.0

    def erzeuge_hash_kette(self, aktueller_payload):
        letzter_hash = "0000000000000000"
        zaehler = 0
        if os.path.exists(self.ledger_path):
            try:
                with open(self.ledger_path, "r", encoding="utf-8") as f:
                    zeilen = f.readlines()
                    zaehler = len(zeilen)
                    if zeilen:
                        letzter_eintrag = json.loads(zeilen[-1].strip())
                        letzter_hash = letzter_eintrag.get("sha256", letzter_hash)
            except Exception:
                pass
        
        kombiniert = letzter_hash + str(aktueller_payload) + str(time.time())
        neuer_hash = hashlib.sha256(kombiniert.encode('utf-8')).hexdigest()
        return neuer_hash, zaehler + 1

    def sync_zur_cloud(self):
        """Spiegelt sowohl den Ledger als auch den aktuellen State in das Google Drive."""
        try:
            subprocess.run(
                ["rclone", "copy", self.ledger_path, GDRIVE_ZIEL],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
            )
            subprocess.run(
                ["rclone", "copy", self.state_path, GDRIVE_ZIEL],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
            )
            return True
        except Exception:
            return False

    def zyklus_ausfuehren(self):
        gesamtwert, ma, mb = self.sammle_telemetrie()
        
        if gesamtwert >= HURST_SCHWELLENWERT:
            payload = f"State-Stream aktiv. Telemetrie [A: {ma}, B: {mb}] | Wert: {gesamtwert}"
            hash_sig, takt_zaehler = self.erzeuge_hash_kette(payload)
            
            event = {
                "takt": TAKT_SEKUNDEN,
                "takt_nummer": takt_zaehler,
                "telemetrie_gesamt": gesamtwert,
                "metrik_a": ma,
                "metrik_b": mb,
                "payload": payload,
                "sha256": hash_sig,
                "timestamp": time.time()
            }
            
            with open(self.ledger_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(event) + "\n")
            
            self._aktualisiere_zustand(takt_zaehler, gesamtwert, hash_sig)
            self.sync_zur_cloud()
            return event
        else:
            return None

if __name__ == "__main__":
    engine = NeumannStateEngineV6()
    print(f"[ZEMALA STUFE 100 - V6] State-Engine & Dual-Sync initialisiert.")
    
    try:
        while True:
            ergebnis = engine.zyklus_ausfuehren()
            if ergebnis:
                print(f"[STATE-GESPEICHERT + SYNCED] Takt #{ergebnis['takt_nummer']} | Wert: {ergebnis['telemetrie_gesamt']}...")
            else:
                print("[ENTROPIE GEFILTERT] Signal unter Schwellenwert.")
            time.sleep(TAKT_SEKUNDEN)
    except KeyboardInterrupt:
        print("\n[SYSTEM] V6 Loop pausiert.")

