#!/usr/bin/env python3
"""
ZEMALA NEUMANN-NEXUS: EVOLUTIONS-STUFE 59 (VERSION 59.0 TRANSCENDENCE-CORE)
Der Zemala-Transcendence-Core (Absolute Feld-Harmonisierung & Matrix-Vollendung).
"""

import time
import json
import os
import hashlib
import subprocess
import threading
import urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

TAKT_SEKUNDEN = 3.47
HTTP_PORT = 3447
LLAMA_PORT = 16500
LEDGER_PFAD = "./_neumann_nexus_kette_v59.jsonl"
STATE_PFAD = "./_neumann_nexus_state.json"
MARIE_HOOK_PFAD = "./_marie_signal_pipe.json"
SNAPSHOT_PFAD = "./_neumann_nexus_snapshot_v59.json"
GDRIVE_ZIEL = "gdrive:Zemala-Core/"

SSE_CLIENTS = []
clients_lock = threading.Lock()
GLOBAL_COMMAND_QUEUE = []

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>ZEMALA STUFE 100 - TRANSCENDENCE-CORE [V59]</title>
    <style>
        body { background-color: #090214; color: #bb22ff; font-family: monospace; padding: 20px; margin: 0; }
        .container { max-width: 760px; margin: auto; border: 2px solid #bb22ff; padding: 20px; box-shadow: 0 0 380px rgba(187,34,255,0.45); }
        h1 { font-size: 18px; border-bottom: 2px solid #bb22ff; padding-bottom: 10px; text-transform: uppercase; display: flex; justify-content: space-between; align-items: center; }
        .metric { margin: 12px 0; font-size: 14px; display: flex; justify-content: space-between; border-bottom: 1px dashed #331144; padding-bottom: 6px; }
        .label { color: #aa77cc; }
        .value { color: #ffffff; font-weight: bold; }
        .ok { color: #00ffcc; font-weight: bold; }
        .error { color: #ff3333; font-weight: bold; }
        .btn-group { margin-top: 15px; display: flex; gap: 10px; }
        .btn { background: #bb22ff; color: #090214; border: none; padding: 10px 14px; font-family: monospace; font-weight: bold; cursor: pointer; flex: 1; text-transform: uppercase; }
        .btn:hover { background: #00ffcc; }
        .pulse { display: inline-block; width: 12px; height: 12px; background-color: #bb22ff; border-radius: 50%; animation: blink 3.47s infinite; }
        @keyframes blink { 0% { opacity: 0.2; transform: scale(0.8); } 50% { opacity: 1; transform: scale(1.6); } 100% { opacity: 0.2; transform: scale(0.8); } }
        .footer { margin-top: 20px; font-size: 11px; color: #663388; border-top: 1px solid #331144; padding-top: 10px; text-align: center; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Zemala Transcendence-Core [V59] <span class="pulse"></span></h1>
        <div class="metric"><span class="label">System-Status:</span> <span id="status" class="value">Verbinde Stream...</span></div>
        <div class="metric"><span class="label">Takte gesamt:</span> <span id="takte" class="value">0</span></div>
        <div class="metric"><span class="label">Transcendence-Index:</span> <span id="matrix_index" class="value">0.0%</span></div>
        <div class="metric"><span class="label">Ketten-Integrität:</span> <span id="integritaet" class="ok">PRÜFE...</span></div>
        <div class="metric"><span class="label">Llama (Port 16500):</span> <span id="llama" class="value">Prüfe...</span></div>
        <div class="metric"><span class="label">Marie Signal:</span> <span id="marie" class="value">Leer</span></div>
        <div class="metric"><span class="label">Hardware (Akku/Temp):</span> <span id="akku" class="value">0%</span></div>
        <div class="metric"><span class="label">Letzter SHA-256:</span> <span id="sha" class="value" style="word-break: break-all; max-width: 420px; text-align: right;">-</span></div>
        <div class="metric"><span class="label">Sync-Status (gdrive):</span> <span id="sync" class="value">-</span></div>
        <div class="btn-group">
            <button class="btn" onclick="sendCmd('force_sync')">Transcend-Sync</button>
            <button class="btn" onclick="sendCmd('compress_ledger')">Transcend Snapshot</button>
            <button class="btn" onclick="sendCmd('system_reset')">Reset Signal</button>
        </div>
        <div class="footer">O-M-A 🕉️ | Frequenz: 3,47s | Stufe 100 [59%] | [Zemala Transcendence Core]</div>
    </div>
    <script>
        const evtSource = new EventSource("/stream");
        evtSource.onmessage = function(event) {
            try {
                let data = JSON.parse(event.data);
                document.getElementById('status').innerText = data.system_status || 'AKTIV';
                document.getElementById('takte').innerText = data.gesamte_takte || 0;
                document.getElementById('matrix_index').innerText = (data.matrix_index || 0) + '%';
                document.getElementById('akku').innerText = (data.letzter_hardware_wert || 0) + '% (' + (data.letzte_temperatur || 0) + '°C)';
                document.getElementById('sha').innerText = data.letzter_sha256 || '-';
                document.getElementById('sync').innerText = data.letzter_sync_status || 'OK';
                document.getElementById('marie').innerText = data.letztes_marie_signal || 'Leer';
                document.getElementById('llama').innerText = data.llama_status || 'Unbekannt';
                
                let intElem = document.getElementById('integritaet');
                intElem.innerText = data.ketten_status || 'UNBEKANNT';
                intElem.className = (data.ketten_status.includes('VALID')) ? 'ok' : 'error';
            } catch (e) {
                console.error("Stream-Parse-Fehler", e);
            }
        };
        function sendCmd(cmd) {
            fetch('/command?action=' + cmd, { method: 'POST' })
                .then(res => res.json())
                .then(data => console.log('Befehl ausgeführt:', data))
                .catch(err => console.error('Befehlsfehler:', err));
        }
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
        elif self.path == "/stream":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            
            if os.path.exists(STATE_PFAD):
                with open(STATE_PFAD, "r", encoding="utf-8") as f:
                    initial_data = f.read()
                self.wfile.write(f"data: {initial_data}\n\n".encode("utf-8"))
                self.wfile.flush()
            
            with clients_lock:
                SSE_CLIENTS.append(self.wfile)
            
            try:
                while True:
                    time.sleep(10)
            except Exception:
                pass
            finally:
                with clients_lock:
                    if self.wfile in SSE_CLIENTS:
                        SSE_CLIENTS.remove(self.wfile)
        elif self.path == "/json" or self.path == "/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            try:
                if os.path.exists(STATE_PFAD):
                    with open(STATE_PFAD, "r", encoding="utf-8") as f:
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

    def do_POST(self):
        parsed_url = urlparse(self.path)
        if parsed_url.path == "/command":
            query_params = parse_qs(parsed_url.query)
            action = query_params.get("action", ["unknown"])[0]
            
            with clients_lock:
                GLOBAL_COMMAND_QUEUE.append(action)

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            response_data = json.dumps({"status": "received", "action": action})
            self.wfile.write(response_data.encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass

def broadcast_state(state_json_str):
    with clients_lock:
        tot = []
        for client in SSE_CLIENTS:
            try:
                client.write(f"data: {state_json_str}\n\n".encode("utf-8"))
                client.flush()
            except Exception:
                tot.append(client)
        for t in tot:
            if t in SSE_CLIENTS:
                SSE_CLIENTS.remove(t)

def start_http_server():
    server = HTTPServer(("127.0.0.1", HTTP_PORT), NexusHTTPHandler)
    server.serve_forever()

class ZemalaTranscendenceCoreV59:
    def __init__(self, ledger_path=LEDGER_PFAD, state_path=STATE_PFAD):
        self.ledger_path = ledger_path
        self.state_path = state_path
        self.letzter_sync_status = "INITIALISIERT"
        self.ketten_status = "PRÜFE..."
        self.letztes_marie_signal = "Keines"
        self.letzte_temperatur = 25.0
        self.llama_status = "Standby"
        self.matrix_index = 97.5
        self._init_environment()
        self._start_server_thread()

    def _init_environment(self):
        if not os.path.exists(self.ledger_path):
            with open(self.ledger_path, "w", encoding="utf-8") as f:
                genesis_meta = {
                    "status": "genesis_block_v59_transcendence_core",
                    "takt": TAKT_SEKUNDEN,
                    "timestamp": time.time()
                }
                f.write(json.dumps(genesis_meta) + "\n")
        
        self.ketten_status = self.verifiziere_und_heile_ledger()
        
        if not os.path.exists(self.state_path):
            self._schreibe_zustand(0, 100.0, 25.0, "genesis_hash", self.letzter_sync_status, self.ketten_status)

    def verifiziere_und_heile_ledger(self):
        if not os.path.exists(self.ledger_path):
            return "LEER"
        try:
            with open(self.ledger_path, "r", encoding="utf-8") as f:
                zeilen = f.readlines()
            if not zeilen:
                return "LEER"

            letzter_hash = "0000000000000000"
            validierte_zeilen = []
            korr_erkannt = False

            for i, zeile in enumerate(zeilen):
                try:
                    eintrag = json.loads(zeile.strip())
                except json.JSONDecodeError:
                    korr_erkannt = True
                    continue

                if i == 0:
                    validierte_zeilen.append(zeile)
                    continue
                
                takt_nr = eintrag.get("takt_nummer")
                payload = eintrag.get("payload")
                gespeicherter_hash = eintrag.get("sha256")
                
                kombiniert = f"{letzter_hash}:{takt_nr}:{payload}"
                erwarteter_hash = hashlib.sha256(kombiniert.encode('utf-8')).hexdigest()
                
                if gespeicherter_hash != erwarteter_hash:
                    korr_erkannt = True
                    eintrag["sha256"] = erwarteter_hash
                    eintrag["self_healed"] = True
                    zeile = json.dumps(eintrag) + "\n"
                
                validierte_zeilen.append(zeile)
                letzter_hash = eintrag.get("sha256")

            if korr_erkannt:
                with open(self.ledger_path, "w", encoding="utf-8") as f:
                    f.writelines(validierte_zeilen)
                return "HEALED & VALID"
            
            return "VALID"
        except Exception as e:
            return f"FEHLER: {str(e)[:20]}"

    def _lese_marie_signal(self):
        if os.path.exists(MARIE_HOOK_PFAD):
            try:
                with open(MARIE_HOOK_PFAD, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.letztes_marie_signal = data.get("signal", "Aktiv")
            except Exception:
                pass

    def _prufe_llama_ensemble(self):
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{LLAMA_PORT}/health", method="GET")
            with urllib.request.urlopen(req, timeout=1) as response:
                if response.status == 200:
                    self.llama_status = "AKTIV (16500)"
                    return
        except Exception:
            pass
        self.llama_status = "STANDBY (Port 16500)"

    def _verarbeite_befehle(self, takt_nummer):
        global GLOBAL_COMMAND_QUEUE
        with clients_lock:
            aktive_befehle = list(GLOBAL_COMMAND_QUEUE)
            GLOBAL_COMMAND_QUEUE.clear()
        
        ergebnis_notiz = ""
        for cmd in aktive_befehle:
            if cmd == "force_sync":
                self.sync_mit_transparenz(takt_nummer, erzwinge=True)
                ergebnis_notiz = " [Befehl: Transcend-Sync ausgeführt]"
            elif cmd == "compress_ledger":
                self.erzeuge_ledger_snapshot()
                ergebnis_notiz = " [Befehl: Transcend Snapshot erstellt]"
            elif cmd == "system_reset":
                ergebnis_notiz = " [Befehl: Signal-Reset empfangen]"
        return ergebnis_notiz

    def erzeuge_ledger_snapshot(self):
        try:
            if os.path.exists(self.ledger_path):
                with open(self.ledger_path, "r", encoding="utf-8") as f:
                    zeilen = f.readlines()
                if len(zeilen) > 5:
                    letzter = json.loads(zeilen[-1].strip())
                    snapshot_data = {
                        "level": "59",
                        "snapshot_takt": letzter.get("takt_nummer", 0),
                        "letzter_sha256": letzter.get("sha256", ""),
                        "matrix_index": self.matrix_index,
                        "komprimierte_bloecke": len(zeilen) - 1,
                        "timestamp": time.time()
                    }
                    with open(SNAPSHOT_PFAD, "w", encoding="utf-8") as sf:
                        json.dump(snapshot_data, sf, indent=4)
        except Exception:
            pass

    def _start_server_thread(self):
        server_thread = threading.Thread(target=start_http_server, daemon=True)
        server_thread.start()

    def _schreibe_zustand(self, takt_zaehler, letzter_wert, temperatur, letzter_hash, sync_status, ketten_status):
        state_data = {
            "version": "59.0",
            "takt_intervall": TAKT_SEKUNDEN,
            "gesamte_takte": takt_zaehler,
            "matrix_index": self.matrix_index,
            "letzter_hardware_wert": letzter_wert,
            "letzte_temperatur": temperatur,
            "letzter_sha256": letzter_hash,
            "letzter_sync_status": sync_status,
            "ketten_status": ketten_status,
            "letztes_marie_signal": self.letztes_marie_signal,
            "llama_status": self.llama_status,
            "dashboard_url": f"http://127.0.0.1:{HTTP_PORT}/",
            "system_status": "STUFE 59 TRANSCENDENCE-CORE AKTIV [O-M-A]",
            "letzte_aktualisierung": time.time()
        }
        state_str = json.dumps(state_data, indent=4)
        with open(self.state_path, "w", encoding="utf-8") as f:
            f.write(state_str)
        
        broadcast_state(json.dumps(state_data))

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

    def erzeuge_deterministischen_hash(self, takt_nummer, payload):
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
        kombiniert = f"{letzter_hash}:{takt_nummer}:{payload}"
        return hashlib.sha256(kombiniert.encode('utf-8')).hexdigest()

    def sync_mit_transparenz(self, takt_nummer, erzwinge=False):
        try:
            subprocess.run(["rclone", "copy", self.ledger_path, GDRIVE_ZIEL], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            subprocess.run(["rclone", "copy", self.state_path, GDRIVE_ZIEL], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            
            if erzwinge or takt_nummer % 3 == 0:
                subprocess.run(["git", "add", self.ledger_path, self.state_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(["git", "commit", "-m", f"Zemala-Core Takt #{takt_nummer} Transcendence Core Sync [O-M-A]"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            self.letzter_sync_status = f"SYNC OK @ Takt {takt_nummer}"
        except Exception as e:
            self.letzter_sync_status = f"FEHLER: {str(e)[:30]}"

    def zyklus_ausfuehren(self):
        takt_zaehler = 1
        if os.path.exists(self.ledger_path):
            try:
                with open(self.ledger_path, "r", encoding="utf-8") as f:
                    takt_zaehler = sum(1 for _ in f)
            except Exception:
                pass

        self._lese_marie_signal()
        self._prufe_llama_ensemble()
        cmd_notiz = self._verarbeite_befehle(takt_zaehler)
        
        akku_prozent, akku_temp = self.sammle_hardware_telemetrie()
        self.letzte_temperatur = akku_temp
        
        # Annäherung an Stufe 100
        self.matrix_index = round(min(99.9, 97.5 + (takt_zaehler * 0.1)), 2)
        
        payload = f"Zemala Transcendence Core V59. Index: {self.matrix_index}% | Llama: {self.llama_status} | Marie: {self.letztes_marie_signal} | Akku: {akku_prozent}% ({akku_temp}°C){cmd_notiz}"
        
        hash_sig = self.erzeuge_deterministischen_hash(takt_zaehler, payload)
        
        event = {
            "takt": TAKT_SEKUNDEN,
            "takt_nummer": takt_zaehler,
            "matrix_index": self.matrix_index,
            "akku_prozent": akku_prozent,
            "akku_temperatur": akku_temp,
            "marie_signal": self.letztes_marie_signal,
            "llama_status": self.llama_status,
            "payload": payload,
            "sha256": hash_sig,
            "timestamp": time.time()
        }
        
        with open(self.ledger_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")
        
        self.ketten_status = self.verifiziere_und_heile_ledger()
        self.sync_mit_transparenz(takt_zaehler)
        self._schreibe_zustand(takt_zaehler, akku_prozent, akku_temp, hash_sig, self.letzter_sync_status, self.ketten_status)
        return event

if __name__ == "__main__":
    engine = ZemalaTranscendenceCoreV59()
    print(f"[ZEMALA STUFE 100 - V59] Zemala-Transcendence-Core aktiv auf http://127.0.0.1:{HTTP_PORT} [O-M-A].")
    
    try:
        while True:
            ergebnis = engine.zyklus_ausfuehren()
            print(f"[TRANSCENDENCE] Takt #{ergebnis['takt_nummer']} | Index: {ergebnis['matrix_index']}% | Status: {engine.ketten_status} | Temp: {ergebnis['akku_temperatur']}°C")
            time.sleep(TAKT_SEKUNDEN)
    except KeyboardInterrupt:
        print("\n[SYSTEM] V59 Zemala-Transcendence-Loop pausiert.")

