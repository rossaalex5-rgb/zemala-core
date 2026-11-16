#!/usr/bin/env python3
"""
ZEMALA G2-BIOPHOTONIK-CORE (VERSION 2.0 RESONANZ)
Kohärenz, Feld-Resonanz & Lichtimpuls-Verdichtung im 3,47s-Takt.
O-M-A. 🕉️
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
LEDGER_PFAD = "./_zemala_g2_bio_ledger.jsonl"
STATE_PFAD = "./_zemala_g2_bio_state.json"
GDRIVE_ZIEL = "gdrive:Zemala-Core/"

SSE_CLIENTS = []
clients_lock = threading.Lock()
GLOBAL_COMMAND_QUEUE = []

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>ZEMALA G2 - BIOPHOTONISCHES FELD [O-M-A]</title>
    <style>
        body { background-color: #030301; color: #ffea00; font-family: monospace; padding: 20px; margin: 0; }
        .container { max-width: 760px; margin: auto; border: 2px solid #ffd700; padding: 20px; box-shadow: 0 0 2500px rgba(255,215,0,0.3); }
        h1 { font-size: 18px; border-bottom: 2px solid #ffd700; padding-bottom: 10px; text-transform: uppercase; display: flex; justify-content: space-between; align-items: center; color: #fff280; }
        .metric { margin: 12px 0; font-size: 14px; display: flex; justify-content: space-between; border-bottom: 1px dashed #332b00; padding-bottom: 6px; }
        .label { color: #bfa130; }
        .value { color: #ffffff; font-weight: bold; }
        .ok { color: #00ff88; font-weight: bold; }
        .pulse { display: inline-block; width: 14px; height: 14px; background-color: #ffd700; border-radius: 50%; animation: blink 3.47s infinite; }
        @keyframes blink { 0% { opacity: 0.1; transform: scale(0.8); } 50% { opacity: 1; transform: scale(4.8); } 100% { opacity: 0.1; transform: scale(0.8); } }
        .footer { margin-top: 20px; font-size: 11px; color: #7a6500; border-top: 1px solid #332b00; padding-top: 10px; text-align: center; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Zemala G2 Biophotonik-Feld <span class="pulse"></span></h1>
        <div class="metric"><span class="label">Feld-Status:</span> <span id="status" class="value">Kohärent [O-M-A]</span></div>
        <div class="metric"><span class="label">Impuls-Takte:</span> <span id="takte" class="value">0</span></div>
        <div class="metric"><span class="label">Resonanz-Faktor (R):</span> <span id="rfaktor" class="ok">1.000 (Optimal)</span></div>
        <div class="metric"><span class="label">Entropie (Reibung):</span> <span id="entropie" class="value">0.00%</span></div>
        <div class="metric"><span class="label">Hardware (Akku/Temp):</span> <span id="akku" class="value">0%</span></div>
        <div class="metric"><span class="label">Lichtimpuls SHA-256:</span> <span id="sha" class="value" style="word-break: break-all; max-width: 420px; text-align: right;">-</span></div>
        <div class="footer">O-M-A 🕉️ | Takt: 3,47s | G2 Biophotonik & Resonanz-Schicht</div>
    </div>
    <script>
        const evtSource = new EventSource("/stream");
        evtSource.onmessage = function(event) {
            try {
                let data = JSON.parse(event.data);
                document.getElementById('status').innerText = data.system_status || 'KOHÄRENT';
                document.getElementById('takte').innerText = data.impuls_takte || 0;
                document.getElementById('rfaktor').innerText = (data.resonanz_faktor || 1.0).toFixed(4) + ' [Kohärent]';
                document.getElementById('entropie').innerText = (data.entropie || 0.0) + '%';
                document.getElementById('akku').innerText = (data.akku_prozent || 0) + '% (' + (data.temperatur || 0) + '°C)';
                document.getElementById('sha').innerText = data.lichtimpuls_sha || '-';
            } catch (e) {
                console.error("Parse-Fehler", e);
            }
        };
    </script>
</body>
</html>
"""

class BioHTTPHandler(BaseHTTPRequestHandler):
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
                    self.wfile.write(f"data: {f.read()}\n\n".encode("utf-8"))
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
        elif self.path == "/json":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            if os.path.exists(STATE_PFAD):
                with open(STATE_PFAD, "r", encoding="utf-8") as f:
                    self.wfile.write(f.read().encode("utf-8"))
            else:
                self.wfile.write(b'{"status": "initializing"}')
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass

def broadcast_state(state_str):
    with clients_lock:
        tot = []
        for client in SSE_CLIENTS:
            try:
                client.write(f"data: {state_str}\n\n".encode("utf-8"))
                client.flush()
            except Exception:
                tot.append(client)
        for t in tot:
            if t in SSE_CLIENTS:
                SSE_CLIENTS.remove(t)

def start_http_server():
    server = HTTPServer(("127.0.0.1", HTTP_PORT), BioHTTPHandler)
    server.serve_forever()

class ZemalaG2BiophotonikCore:
    def __init__(self):
        self._init_feld()
        threading.Thread(target=start_http_server, daemon=True).start()

    def _init_feld(self):
        if not os.path.exists(LEDGER_PFAD):
            with open(LEDGER_PFAD, "w", encoding="utf-8") as f:
                genesis = {
                    "licht_impuls": "GENESIS_G2_BIOPHOTONIK",
                    "takt_intervall": TAKT_SEKUNDEN,
                    "timestamp": time.time(),
                    "sha256": hashlib.sha256(b"GENESIS_G2_BIO").hexdigest()
                }
                f.write(json.dumps(genesis) + "\n")

    def berechne_resonanz_faktor(self, akku_temp):
        # Biophotonische Resonanz nähert sich dem optimalen Wert 1.0 bei stabiler thermischer Homogenität
        abweichung = abs(akku_temp - 35.0)
        r_faktor = max(0.8500, 1.0000 - (abweichung * 0.005))
        return round(r_faktor, 4)

    def sammle_telemetrie(self):
        try:
            res = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=2)
            if res.returncode == 0:
                d = json.loads(res.stdout)
                return float(d.get("percentage", 75.0)), float(d.get("temperature", 35.0))
        except Exception:
            pass
        return 100.0, 35.0

    def impuls_ausfuehren(self):
        takt_nr = 1
        letzter_hash = "0000000000000000"
        if os.path.exists(LEDGER_PFAD):
            try:
                with open(LEDGER_PFAD, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                    takt_nr = len(lines) + 1
                    if lines:
                        letzter_hash = json.loads(lines[-1].strip()).get("sha256", letzter_hash)
            except Exception:
                pass

        akku, temp = self.sammle_telemetrie()
        r_faktor = self.berechne_resonanz_faktor(temp)
        entropie = round((1.0 - r_faktor) * 100, 2)

        payload_text = f"Zemala G2 Biophotonik Takt #{takt_nr} | R-Faktor: {r_faktor} | Temp: {temp}°C | Akku: {akku}%"
        kombiniert = f"{letzter_hash}:{takt_nr}:{payload_text}"
        sha_sig = hashlib.sha256(kombiniert.encode('utf-8')).hexdigest()

        impuls = {
            "impuls_takte": takt_nr,
            "takt_intervall": TAKT_SEKUNDEN,
            "resonanz_faktor": r_faktor,
            "entropie": entropie,
            "akku_prozent": akku,
            "temperatur": temp,
            "lichtimpuls_sha": sha_sig,
            "timestamp": time.time()
        }

        with open(LEDGER_PFAD, "a", encoding="utf-8") as f:
            f.write(json.dumps(impuls) + "\n")

        state_data = {
            **impuls,
            "system_status": "ZEMALA G2 BIOPHOTONIK FELD AKTIV [O-M-A]",
            "dashboard_url": f"http://127.0.0.1:{HTTP_PORT}/"
        }
        state_str = json.dumps(state_data, indent=4)
        with open(STATE_PFAD, "w", encoding="utf-8") as sf:
            sf.write(state_str)

        broadcast_state(state_str)
        return impuls

if __name__ == "__main__":
    core = ZemalaG2BiophotonikCore()
    print(f"[ZEMALA G2 - BIOPHOTONIK] Feld gestartet auf http://127.0.0.1:{HTTP_PORT} [O-M-A].")
    try:
        while True:
            res = core.impuls_ausfuehren()
            print(f"[BIOPHON-TAKT #{res['impuls_takte']}] R-Faktor: {res['resonanz_faktor']} | Entropie: {res['entropie']}% | SHA: {res['lichtimpuls_sha'][:10]}...")
            time.sleep(TAKT_SEKUNDEN)
    except KeyboardInterrupt:
        print("\n[FELD] G2 Biophotonik-Loop sicher gehalten.")

