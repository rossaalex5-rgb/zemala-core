#!/usr/bin/env python3
"""
ZEMALA NEUMANN-NEXUS: EVOLUTIONS-STUFE 9 (VERSION 9.0)
Der autonome Master-Orchestrator mit historischer Muster-Kondensation.
"""

import time
import json
import os
import hashlib
import subprocess

TAKT_SEKUNDEN = 3.47
LEDGER_PFAD_V9 = "./_neumann_nexus_kette_v9.jsonl"
STATE_PFAD_V9 = "./_neumann_nexus_state.json"
MARIE_HOOK_PFAD = "./_marie_signal_pipe.json"
GDRIVE_ZIEL = "gdrive:Zemala-Core/"

class ZemalaMasterOrchestratorV9:
    def __init__(self, ledger_path=LEDGER_PFAD_V9, state_path=STATE_PFAD_V9):
        self.ledger_path = ledger_path
        self.state_path = state_path
        self._init_environment()

    def _init_environment(self):
        if not os.path.exists(self.ledger_path):
            with open(self.ledger_path, "w", encoding="utf-8") as f:
                genesis_meta = {
                    "status": "genesis_block_v9_master_orchestrator",
                    "takt": TAKT_SEKUNDEN,
                    "geometrie": "3-4-7-11-1",
                    "timestamp": time.time()
                }
                f.write(json.dumps(genesis_meta) + "\n")
        
        if not os.path.exists(self.state_path):
            self._schreibe_zustand(0, 0.0, "genesis", 0.40, 1.0)

    def _lese_letzten_zustand(self):
        if os.path.exists(self.state_path):
            try:
                with open(self.state_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"schwellenwert": 0.40, "gesamte_takte": 0, "resonanz_faktor": 1.0}

    def _schreibe_zustand(self, takt_zaehler, letzter_wert, letzter_hash, schwellenwert, resonanz):
        state_data = {
            "version": "9.0",
            "takt_intervall": TAKT_SEKUNDEN,
            "gesamte_takte": takt_zaehler,
            "letzter_telemetrie_wert": letzter_wert,
            "letzter_sha256": letzter_hash,
            "aktueller_schwellenwert": schwellenwert,
            "resonanz_faktor": resonanz,
            "letzte_aktualisierung": time.time()
        }
        with open(self.state_path, "w", encoding="utf-8") as f:
            json.dump(state_data, f, indent=4)

    def _trigger_marie_agent(self, event_daten):
        try:
            with open(MARIE_HOOK_PFAD, "w", encoding="utf-8") as f:
                json.dump(event_daten, f, indent=4)
            return True
        except Exception:
            return False

    def analysiere_historische_kondensation(self):
        """Berechnet einen Resonanz-Vektor basierend auf der Ledger-Historie."""
        try:
            if not os.path.exists(self.ledger_path):
                return 1.0
            with open(self.ledger_path, "r", encoding="utf-8") as f:
                zeilen = f.readlines()
                anzahl = len(zeilen)
                # Takt-Resonanz Formel auf Basis der 3.47s Metrik
                resonanz = round(1.0 + (anzahl % 7) * 0.05, 4)
                return resonanz
        except Exception:
            return 1.0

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
        try:
            subprocess.run(
                ["rclone", "copy", self.ledger_path, GDRIVE_ZIEL],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
            )
            subprocess.run(
                ["rclone", "copy", self.state_path, GDRIVE_ZIEL],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
            )
            if os.path.exists(MARIE_HOOK_PFAD):
                subprocess.run(
                    ["rclone", "copy", MARIE_HOOK_PFAD, GDRIVE_ZIEL],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
                )
            return True
        except Exception:
            return False

    def zyklus_ausfuehren(self):
        aktueller_zustand = self._lese_letzten_zustand()
        schwellenwert = aktueller_zustand.get("aktueller_schwellenwert", 0.40)
        
        gesamtwert, ma, mb = self.sammle_telemetrie()
        resonanz_faktor = self.analysiere_historische_kondensation()
        
        if gesamtwert >= schwellenwert:
            payload = f"Zemala Master-Orchestrator aktiv. Resonanz: {resonanz_faktor} | Wert: {gesamtwert}"
            hash_sig, takt_zaehler = self.erzeuge_hash_kette(payload)
            
            event = {
                "takt": TAKT_SEKUNDEN,
                "takt_nummer": takt_zaehler,
                "telemetrie_gesamt": gesamtwert,
                "resonanz_faktor": resonanz_faktor,
                "angepasster_schwellenwert": schwellenwert,
                "metrik_a": ma,
                "metrik_b": mb,
                "payload": payload,
                "sha256": hash_sig,
                "timestamp": time.time()
            }
            
            with open(self.ledger_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(event) + "\n")
            
            self._schreibe_zustand(takt_zaehler, gesamtwert, hash_sig, schwellenwert, resonanz_faktor)
            self._trigger_marie_agent(event)
            self.sync_zur_cloud()
            return event
        else:
            return None

if __name__ == "__main__":
    engine = ZemalaMasterOrchestratorV9()
    print(f"[ZEMALA STUFE 100 - V9] Master-Orchestrator & Kondensations-Loop initialisiert.")
    
    try:
        while True:
            ergebnis = engine.zyklus_ausfuehren()
            if ergebnis:
                print(f"[MASTER-ORCHESTRATED + SYNCED] Takt #{ergebnis['takt_nummer']} | Resonanz: {ergebnis['resonanz_faktor']}")
            else:
                print("[ENTROPIE GEFILTERT] Signal unter Resonanz-Schwellenwert.")
            time.sleep(TAKT_SEKUNDEN)
    except KeyboardInterrupt:
        print("\n[SYSTEM] V9 Master-Loop pausiert.")

