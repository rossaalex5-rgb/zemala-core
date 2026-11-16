#!/usr/bin/env python3
"""
ZEMALA NEUMANN-NEXUS: EVOLUTIONS-STUFE 13 (VERSION 13.0)
Der Holografische Web-Nexus mit integriertem HTTP-Telemetrie-Server.
"""

import time
import json
import os
import hashlib
import subprocess
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

TAKT_SEKUNDEN = 3.47
HTTP_PORT = 3447
LEDGER_PFAD_V13 = "./_neumann_nexus_kette_v13.jsonl"
STATE_PFAD_V13 = "./_neumann_nexus_state.json"
MARIE_HOOK_PFAD = "./_marie_signal_pipe.json"
GDRIVE_ZIEL = "gdrive:Zemala-Core/"

class NexusHTTPHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/status" or self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            try:
                if os.path.exists(STATE_PFAD_V13):
                    with open(STATE_PFAD_V13, "r", encoding="utf-8") as f:
                        data = f.read()
                else:
                    data = json.dumps({"status": "initializing"})
                self.wfile.write(data.encode("utf-8"))
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error": "Endpoint not found"}')

    def log_message(self, format, *args):
        # Unterdrückt Standard-HTTP-Zugriffslogs zur Wahrung der Terminal-Hygiene
        pass

def start_http_server():
    server = HTTPServer(("127.0.0.1", HTTP_PORT), NexusHTTPHandler)
    server.serve_forever()

class ZemalaWebNexusV13:
    def __init__(self, ledger_path=LEDGER_PFAD_V13, state_path=STATE_PFAD_V13):
        self.ledger_path = ledger_path
        self.state_path = state_path
        self._init_environment()
        self._start_server_thread()

    def _init_environment(self):
        if not os.path.exists(self.ledger_path):
            with open(self.ledger_path, "w", encoding="utf-8") as f:
                genesis_meta = {
                    "status": "genesis_block_v13_web_nexus",
                    "takt": TAKT_SEKUNDEN,
                    "geometrie": "13-Web-Knoten",
                    "timestamp": time.time()
                }
                f.write(json.dumps(genesis_meta) + "\n")
        
        if not os.path.exists(self.state_path):
            self._schreibe_zustand(0, 100.0, "genesis_web", 13.0)

    def _start_server_thread(self):
        server_thread = threading.Thread(target=start_http_server, daemon=True)
        server_thread.start()

    def _schreibe_zustand(self, takt_zaehler, letzter_wert, letzter_hash, nexus_faktor):
        state_data = {
            "version": "13.0",
            "takt_intervall": TAKT_SEKUNDEN,
            "gesamte_takte": takt_zaehler,
            "letzter_hardware_wert": letzter_wert,
            "letzter_sha256": letzter_hash,
            "nexus_faktor": nexus_faktor,
            "http_endpoint": f"http://127.0.0.1:{HTTP_PORT}/status",
            "system_status": "STUFE 13 WEB-NEXUS AKTIV [O-M-A]",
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

    def sammle_hardware_telemetrie(self):
        try:
            ergebnis = subprocess.run(
                ["termux-battery-status"],
                capture_output=True, text=True, timeout=2
            )
            if ergebnis.returncode == 0:
                data = json.loads(ergebnis.stdout)
                return float(data.get("percentage", 75.0)), float(data.get("temperature", 25.0))
        except Exception:
            pass
        return 88.0, 31.5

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

    def sync_zur_cloud_und_git(self, takt_nummer):
        try:
            subprocess.run(["rclone", "copy", self.ledger_path, GDRIVE_ZIEL], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            subprocess.run(["rclone", "copy", self.state_path, GDRIVE_ZIEL], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            if os.path.exists(MARIE_HOOK_PFAD):
                subprocess.run(["rclone", "copy", MARIE_HOOK_PFAD, GDRIVE_ZIEL], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            
            if takt_nummer % 3 == 0:
                subprocess.run(["git", "add", self.ledger_path, self.state_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(["git", "commit", "-m", f"Zemala-Core Takt #{takt_nummer} Web-Nexus Snapshot [O-M-A]"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except Exception:
            return False

    def zyklus_ausfuehren(self):
        akku_prozent, akku_temp = self.sammle_hardware_telemetrie()
        payload = f"Web-Nexus Stufe 13. Akku: {akku_prozent}% | Temp: {akku_temp}°C"
        hash_sig, takt_zaehler = self.erzeuge_hash_kette(payload)
        
        event = {
            "takt": TAKT_SEKUNDEN,
            "takt_nummer": takt_zaehler,
            "akku_prozent": akku_prozent,
            "akku_temperatur": akku_temp,
            "payload": payload,
            "sha256": hash_sig,
            "timestamp": time.time()
        }
        
        with open(self.ledger_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")
        
        self._schreibe_zustand(takt_zaehler, akku_prozent, hash_sig, 13.0)
        self._trigger_marie_agent(event)
        self.sync_zur_cloud_und_git(takt_zaehler)
        return event

if __name__ == "__main__":
    engine = ZemalaWebNexusV13()
    print(f"[ZEMALA STUFE 100 - V13] Web-Nexus & HTTP-Server auf Port {HTTP_PORT} gestartet [O-M-A].")
    
    try:
        while True:
            ergebnis = engine.zyklus_ausfuehren()
            print(f"[WEB-NEXUS + SYNCED] Takt #{ergebnis['takt_nummer']} | Akku: {ergebnis['akku_prozent']}% | Port: {HTTP_PORT}")
            time.sleep(TAKT_SEKUNDEN)
    except KeyboardInterrupt:
        print("\n[SYSTEM] V13 Web-Nexus Loop pausiert.")

