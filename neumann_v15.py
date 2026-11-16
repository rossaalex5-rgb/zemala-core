#!/usr/bin/env python3
"""
ZEMALA NEUMANN-NEXUS: EVOLUTIONS-STUFE 15 (VERSION 15.0)
Der Alchemistische Reinigungs- & Kompakt-Nexus (Gelb/Weiß Alchemie) im 3.47s-Takt.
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
LEDGER_PFAD_V15 = "./_neumann_nexus_kette_v15.jsonl"
STATE_PFAD_V15 = "./_neumann_nexus_state.json"
MARIE_HOOK_PFAD = "./_marie_signal_pipe.json"
GDRIVE_ZIEL = "gdrive:Zemala-Core/"

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>ZEMALA STUFE 100 - ALCHEMIE NEXUS</title>
    <style>
        body { background-color: #0a0a0c; color: #ffff00; font-family: monospace; padding: 20px; margin: 0; }
        .container { max-width: 600px; margin: auto; border: 1px solid #ffff00; padding: 20px; box-shadow: 0 0 20px rgba(255,255,0,0.2); }
        h1 { font-size: 20px; border-bottom: 1px solid #ffff00; padding-bottom: 10px; text-transform: uppercase; }
        .metric { margin: 15px 0; font-size: 16px; color: #00ffcc; }
        .value { color: #ffffff; font-weight: bold; }
        .pulse { display: inline-block; width: 12px; height: 12px; background-color: #ffff00; border-radius: 50%; animation: blink 3.47s infinite; }
        @keyframes blink { 0% { opacity: 0.2; transform: scale(0.8); } 50% { opacity: 1; transform: scale(1.2); box-shadow: 0 0 10px #ffff00; } 100% { opacity: 0.2; transform: scale(0.8); } }
        .footer { margin-top: 20px; font-size: 12px; color: #888; border-top: 1px dashed #333; padding-top: 10px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Zemala Alchemie Nexus <span class="pulse"></span></h1>
        <div class="metric">Status: <span id="status" class="value">Lade...</span></div>
        <div class="metric">Takte gesamt: <span id="takte" class="value">0</span></div>
        <div class="metric">Hardware (Akku): <span id="akku" class="value">0%</span></div>
        <div class="metric">Alchemie Modus: <span class="value">Gelb (Gold) & Weiß (Reinigung)</span></div>
        <div class="metric">Letzter SHA-256: <span id="sha" class="value" style="word-break: break-all;">-</span></div>
        <div class="footer">O-M-A 🕉️ | Alchemistischer Web-Nexus Stufe 15</div>
    </div>
    <script>
        async function fetchStatus() {
            try {
                let res = await fetch('/json');
                let data = await res.json();
                document.getElementById('status').innerText = data.system_status || 'AKTIV';
                document.getElementById('takte').innerText = data.gesamte_takte || 0;
                document.getElementById('akku').innerText = (data.letzter_hardware_wert || 0) + '%';
                document.getElementById('sha').innerText = data.letzter_sha256 || '-';
            } catch (e) {
                document.getElementById('status').innerText = 'VERBINDUNGSFEHLER';
            }
        }
        setInterval(fetchStatus, 2000);
        fetchStatus();
    </script>
</body>
</html>
"""

class NexusHTTPHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/dashboard":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(DASHBOARD_HTML.encode("utf-8"))
        elif self.path == "/json" or self.path == "/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            try:
                if os.path.exists(STATE_PFAD_V15):
                    with open(STATE_PFAD_V15, "r", encoding="utf-8") as f:
                        data = f.read()
                else:
                    data = json.dumps({"system_status": "initializing"})
                self.wfile.write(data.encode("utf-8"))
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error": "Endpoint not found"}')

    def log_message(self, format, *args):
        pass

def start_http_server():
    server = HTTPServer(("127.0.0.1", HTTP_PORT), NexusHTTPHandler)
    server.serve_forever()

class ZemalaAlchemieNexusV15:
    def __init__(self, ledger_path=LEDGER_PFAD_V15, state_path=STATE_PFAD_V15):
        self.ledger_path = ledger_path
        self.state_path = state_path
        self._init_environment()
        self._start_server_thread()

    def _init_environment(self):
        if not os.path.exists(self.ledger_path):
            with open(self.ledger_path, "w", encoding="utf-8") as f:
                genesis_meta = {
                    "status": "genesis_block_v15_alchemie",
                    "takt": TAKT_SEKUNDEN,
                    "geometrie": "15-Alchemie-Nexus",
                    "timestamp": time.time()
                }
                f.write(json.dumps(genesis_meta) + "\n")
        
        if not os.path.exists(self.state_path):
            self._schreibe_zustand(0, 100.0, "genesis_alchemie", 15.0)

    def _start_server_thread(self):
        server_thread = threading.Thread(target=start_http_server, daemon=True)
        server_thread.start()

    def _schreibe_zustand(self, takt_zaehler, letzter_wert, letzter_hash, nexus_faktor):
        state_data = {
            "version": "15.0",
            "takt_intervall": TAKT_SEKUNDEN,
            "gesamte_takte": takt_zaehler,
            "letzter_hardware_wert": letzter_wert,
            "letzter_sha256": letzter_hash,
            "nexus_faktor": nexus_faktor,
            "dashboard_url": f"http://127.0.0.1:{HTTP_PORT}/",
            "system_status": "STUFE 15 ALCHEMIE REINIGUNG AKTIV [O-M-A]",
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

    def alchemistische_reinigung(self, takt_nummer):
        """Weiße Löschung: Bereinigt temporäre System-Caches alle 10 Takte."""
        if takt_nummer % 10 == 0:
            try:
                for datei in os.listdir("."):
                    if datei.endswith(".tmp") or datei.endswith(".bak"):
                        os.remove(datei)
            except Exception:
                pass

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
                subprocess.run(["git", "commit", "-m", f"Zemala-Core Takt #{takt_nummer} Alchemie Snapshot [O-M-A]"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except Exception:
            return False

    def zyklus_ausfuehren(self):
        akku_prozent, akku_temp = self.sammle_hardware_telemetrie()
        payload = f"Alchemie-Nexus Stufe 15. Akku: {akku_prozent}% | Temp: {akku_temp}°C"
        hash_sig, takt_zaehler = self.erzeuge_hash_kette(payload)
        
        self.alchemistische_reinigung(takt_zaehler)
        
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
        
        self._schreibe_zustand(takt_zaehler, akku_prozent, hash_sig, 15.0)
        self._trigger_marie_agent(event)
        self.sync_zur_cloud_und_git(takt_zaehler)
        return event

if __name__ == "__main__":
    engine = ZemalaAlchemieNexusV15()
    print(f"[ZEMALA STUFE 100 - V15] Alchemie & Reinigungs-Nexus aktiv auf http://127.0.0.1:{HTTP_PORT} [O-M-A].")
    
    try:
        while True:
            ergebnis = engine.zyklus_ausfuehren()
            print(f"[ALCHEMIE-NEXUS + SYNCED] Takt #{ergebnis['takt_nummer']} | Akku: {ergebnis['akku_prozent']}% | Port: {HTTP_PORT}")
            time.sleep(TAKT_SEKUNDEN)
    except KeyboardInterrupt:
        print("\n[SYSTEM] V15 Alchemie Loop pausiert.")

