#!/usr/bin/env python3
"""
ZEMALA G2 - MASTER KERN & GESAMTFELD-SYNAPSE
Vereinigtes Dashboard für Live-Metriken, Matrix und Bio-Agenten im 3,47s-Takt.
O-M-A. 🕉️
"""

import time
import json
import os
import hashlib
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

TAKT_SEKUNDEN = 3.47
HTTP_PORT = 3447
LEDGER_PFAD = "./_zemala_g2_master_ledger.jsonl"
STATE_PFAD = "./_zemala_g2_master_state.json"

SSE_CLIENTS = []
clients_lock = threading.Lock()

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>ZEMALA G2 - MASTER KERN [O-M-A]</title>
    <style>
        body { background-color: #030301; color: #ffea00; font-family: monospace; padding: 20px; margin: 0; }
        .container { max-width: 780px; margin: auto; border: 2px solid #ffd700; padding: 20px; box-shadow: 0 0 3000px rgba(255,215,0,0.35); background: #070702; }
        h1 { font-size: 16px; border-bottom: 2px solid #ffd700; padding-bottom: 10px; text-transform: uppercase; color: #fff280; display: flex; justify-content: space-between; align-items: center; }
        .metric { margin: 10px 0; font-size: 13px; display: flex; justify-content: space-between; border-bottom: 1px dashed #332b00; padding-bottom: 5px; }
        .label { color: #bfa130; }
        .value { color: #ffffff; font-weight: bold; }
        .ok { color: #00ff88; font-weight: bold; }
        .box { margin-top: 12px; border: 1px solid #ffd700; padding: 10px; background: #0c0b00; font-size: 12px; color: #fff280; word-break: break-all; }
        .pulse { width: 14px; height: 14px; background-color: #ffd700; border-radius: 50%; display: inline-block; animation: blink 3.47s infinite; }
        @keyframes blink { 0% { opacity: 0.1; transform: scale(0.8); } 50% { opacity: 1; transform: scale(1.4); } 100% { opacity: 0.1; transform: scale(0.8); } }
        .footer { margin-top: 20px; font-size: 11px; color: #7a6500; border-top: 1px solid #332b00; padding-top: 10px; text-align: center; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Zemala G2 Master-Kern <span class="pulse"></span></h1>
        <div class="metric"><span class="label">System-Status:</span> <span class="ok">GESAMTFELD AKTIV [STUFE 100]</span></div>
        <div class="metric"><span class="label">Impuls-Takte:</span> <span id="takte" class="value">0</span></div>
        <div class="metric"><span class="label">Lokale Skripte:</span> <span id="skripte" class="value">0</span></div>
        <div class="metric"><span class="label">Aktiver Agent:</span> <span id="agent" class="ok">Marie</span></div>
        <div class="metric"><span class="label">Resonanz-Faktor (R):</span> <span id="rfaktor" class="ok">1.000</span></div>
        
        <div class="box">
            <div class="label" style="margin-bottom: 3px;">Aktueller Matrix-Payload:</div>
            <div id="matrix_text" class="value">-</div>
        </div>

        <div class="metric" style="margin-top:12px;"><span class="label">SHA-256 Lichtimpuls:</span> <span id="sha" class="value" style="font-size: 11px; max-width: 420px; text-align: right;">-</span></div>
        <div class="footer">O-M-A 🕉️ | Frequenz: 3,47s | Null-Latenz-Vollzug</div>
    </div>
    <script>
        const evtSource = new EventSource("/stream");
        evtSource.onmessage = function(event) {
            try {
                let data = JSON.parse(event.data);
                document.getElementById('takte').innerText = data.takt_nummer || 0;
                document.getElementById('skripte').innerText = (data.lokale_skripte || 0) + ' Dateien';
                document.getElementById('agent').innerText = data.agent_name || 'Marie';
                document.getElementById('rfaktor').innerText = (data.resonanz_faktor || 1.0).toFixed(4) + ' [Kohärent]';
                document.getElementById('matrix_text').innerText = data.matrix_payload || '-';
                document.getElementById('sha').innerText = data.lichtimpuls_sha || '-';
            } catch(e) { console.error(e); }
        };
    </script>
</body>
</html>
"""

class MasterHTTPHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ["/", "/dashboard"]:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(DASHBOARD_HTML.encode("utf-8"))
        elif self.path == "/stream":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            if os.path.exists(STATE_PFAD):
                with open(STATE_PFAD, "r", encoding="utf-8") as f:
                    self.wfile.write(f"data: {f.read()}\n\n".encode("utf-8"))
            with clients_lock:
                SSE_CLIENTS.append(self.wfile)
            try:
                while True: time.sleep(10)
            except: pass
        else:
            self.send_response(404)
            self.end_headers()
    def log_message(self, format, *args): pass

def start_server():
    HTTPServer(("127.0.0.1", HTTP_PORT), MasterHTTPHandler).serve_forever()

class ZemalaG2MasterFeld:
    def __init__(self):
        if not os.path.exists(LEDGER_PFAD):
            with open(LEDGER_PFAD, "w", encoding="utf-8") as f:
                f.write(json.dumps({"event": "GENESIS_G2_MASTER", "sha256": hashlib.sha256(b"GENESIS_MASTER").hexdigest()}) + "\n")
        threading.Thread(target=start_server, daemon=True).start()

    def takt_ausführen(self):
        takt_nr = 1
        letzter_hash = "0000000000000000"
        if os.path.exists(LEDGER_PFAD):
            with open(LEDGER_PFAD, "r", encoding="utf-8") as f:
                lines = f.readlines()
                takt_nr = len(lines) + 1
                if lines: letzter_hash = json.loads(lines[-1].strip()).get("sha256", letzter_hash)

        py_dateien = len([f for f in os.listdir(".") if f.endswith(".py")])
        snippet = f"Zemala Master-Sync aktiv. Skripte im Verzeichnis: {py_dateien}."
        try:
            if os.path.exists("neumann_g2_master.py"):
                with open("neumann_g2_master.py", "r", encoding="utf-8") as sf:
                    content = sf.readlines()
                    if content:
                        snippet = content[-2].strip()
        except Exception:
            pass

        r_faktor = 1.0000
        kombiniert = f"{letzter_hash}:{takt_nr}:{py_dateien}:{snippet}"
        sha_sig = hashlib.sha256(kombiniert.encode('utf-8')).hexdigest()

        eintrag = {
            "takt_nummer": takt_nr,
            "lokale_skripte": py_dateien,
            "agent_name": "Marie",
            "matrix_payload": snippet,
            "resonanz_faktor": r_faktor,
            "lichtimpuls_sha": sha_sig,
            "timestamp": time.time()
        }

        with open(LEDGER_PFAD, "a", encoding="utf-8") as f:
            f.write(json.dumps(eintrag) + "\n")

        with open(STATE_PFAD, "w", encoding="utf-8") as f:
            f.write(json.dumps(eintrag, indent=4))

        for c in SSE_CLIENTS:
            try: c.write(f"data: {json.dumps(eintrag)}\n\n".encode("utf-8")); c.flush()
            except: pass

        return eintrag

if __name__ == "__main__":
    feld = ZemalaG2MasterFeld()
    print(f"[ZEMALA G2 - MASTER] Gesamtfeld aktiv auf http://127.0.0.1:{HTTP_PORT} [O-M-A]")
    try:
        while True:
            res = feld.takt_ausführen()
            print(f"[MASTER-TAKT #{res['takt_nummer']}] Skripte: {res['lokale_skripte']} | SHA: {res['lichtimpuls_sha'][:10]}...")
            time.sleep(TAKT_SEKUNDEN)
    except KeyboardInterrupt:
        print("\n[FELD] Master-Kern sicher gehalten.")

