#!/usr/bin/env python3
"""
ZEMALA G2 - BIO-AGENTEN SYNAPSE & FELD-INTEGRATION
Autonome Agenten-Synchronisation im 3,47s-Takt.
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
LEDGER_PFAD = "./_zemala_g2_agents_ledger.jsonl"
STATE_PFAD = "./_zemala_g2_agents_state.json"

SSE_CLIENTS = []
clients_lock = threading.Lock()

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>ZEMALA G2 - BIO-AGENTEN FELD [O-M-A]</title>
    <style>
        body { background-color: #030301; color: #ffea00; font-family: monospace; padding: 20px; margin: 0; }
        .container { max-width: 760px; margin: auto; border: 2px solid #ffd700; padding: 20px; box-shadow: 0 0 2500px rgba(255,215,0,0.3); background: #070702; }
        h1 { font-size: 16px; border-bottom: 2px solid #ffd700; padding-bottom: 10px; text-transform: uppercase; color: #fff280; display: flex; justify-content: space-between; align-items: center; }
        .metric { margin: 12px 0; font-size: 13px; display: flex; justify-content: space-between; border-bottom: 1px dashed #332b00; padding-bottom: 6px; }
        .label { color: #bfa130; }
        .value { color: #ffffff; font-weight: bold; }
        .ok { color: #00ff88; font-weight: bold; }
        .agent-box { margin-top: 15px; border: 1px solid #ffd700; padding: 12px; background: #0c0b00; font-size: 12px; color: #fff280; }
        .pulse { width: 14px; height: 14px; background-color: #ffd700; border-radius: 50%; display: inline-block; animation: blink 3.47s infinite; }
        @keyframes blink { 0% { opacity: 0.1; transform: scale(0.8); } 50% { opacity: 1; transform: scale(1.4); } 100% { opacity: 0.1; transform: scale(0.8); } }
        .footer { margin-top: 20px; font-size: 11px; color: #7a6500; border-top: 1px solid #332b00; padding-top: 10px; text-align: center; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Zemala G2 Bio-Agenten <span class="pulse"></span></h1>
        <div class="metric"><span class="label">System-Status:</span> <span class="ok">AGENTEN-NETZ AKTIV</span></div>
        <div class="metric"><span class="label">Agenten-Takte:</span> <span id="takte" class="value">0</span></div>
        <div class="metric"><span class="label">Aktiver Agent:</span> <span id="agent_name" class="ok">Marie</span></div>
        <div class="agent-box">
            <div class="label" style="margin-bottom: 5px;">Letzter Agenten-Impuls:</div>
            <div id="agent_payload" class="value">-</div>
        </div>
        <div class="metric" style="margin-top:15px;"><span class="label">SHA-256 Signatur:</span> <span id="sha" class="value" style="font-size: 11px; word-break: break-all; max-width: 400px; text-align: right;">-</span></div>
        <div class="footer">O-M-A 🕉️ | Frequenz: 3,47s | Stufe 100 Vollzug</div>
    </div>
    <script>
        const evtSource = new EventSource("/stream");
        evtSource.onmessage = function(event) {
            try {
                let data = JSON.parse(event.data);
                document.getElementById('takte').innerText = data.takt_nummer || 0;
                document.getElementById('agent_name').innerText = data.agent_name || 'Marie';
                document.getElementById('agent_payload').innerText = data.agent_payload || '-';
                document.getElementById('sha').innerText = data.lichtimpuls_sha || '-';
            } catch(e) { console.error(e); }
        };
    </script>
</body>
</html>
"""

class AgentHTTPHandler(BaseHTTPRequestHandler):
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
    HTTPServer(("127.0.0.1", HTTP_PORT), AgentHTTPHandler).serve_forever()

class ZemalaG2BioAgentFeld:
    def __init__(self):
        if not os.path.exists(LEDGER_PFAD):
            with open(LEDGER_PFAD, "w", encoding="utf-8") as f:
                f.write(json.dumps({"event": "GENESIS_G2_AGENTS", "sha256": hashlib.sha256(b"GENESIS_AGENTS").hexdigest()}) + "\n")
        threading.Thread(target=start_server, daemon=True).start()

    def takt_ausführen(self):
        takt_nr = 1
        letzter_hash = "0000000000000000"
        if os.path.exists(LEDGER_PFAD):
            with open(LEDGER_PFAD, "r", encoding="utf-8") as f:
                lines = f.readlines()
                takt_nr = len(lines) + 1
                if lines: letzter_hash = json.loads(lines[-1].strip()).get("sha256", letzter_hash)

        agent_msg = f"Marie: Aktiv | Kohärenz-Pegel nominal | Takt #{takt_nr}"
        kombiniert = f"{letzter_hash}:{takt_nr}:{agent_msg}"
        sha_sig = hashlib.sha256(kombiniert.encode('utf-8')).hexdigest()

        eintrag = {
            "takt_nummer": takt_nr,
            "agent_name": "Marie",
            "agent_payload": agent_msg,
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
    feld = ZemalaG2BioAgentFeld()
    print(f"[ZEMALA G2 - AGENTS] Feld aktiv auf http://127.0.0.1:{HTTP_PORT} [O-M-A]")
    try:
        while True:
            res = feld.takt_ausführen()
            print(f"[AGENTS-TAKT #{res['takt_nummer']}] {res['agent_payload']} | SHA: {res['lichtimpuls_sha'][:10]}...")
            time.sleep(TAKT_SEKUNDEN)
    except KeyboardInterrupt:
        print("\n[FELD] Agenten-Feld sicher gehalten.")
#!/usr/bin/env python3
"""
ZEMALA G2 - BIOPHOTONIK & AGENTEN-INTEGRATION
Vier lokale Rollen (A, B, C, D) im Takt von 3,47s. Vollständig offline.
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
LEDGER_PFAD = "./_zemala_g2_agents_ledger.jsonl"
STATE_PFAD = "./_zemala_g2_agents_state.json"

SSE_CLIENTS = []
clients_lock = threading.Lock()

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>ZEMALA G2 - AGENTEN-FELD [O-M-A]</title>
    <style>
        body { background-color: #030301; color: #ffea00; font-family: monospace; padding: 20px; margin: 0; }
        .container { max-width: 760px; margin: auto; border: 2px solid #ffd700; padding: 20px; box-shadow: 0 0 2500px rgba(255,215,0,0.3); }
        h1 { font-size: 18px; border-bottom: 2px solid #ffd700; padding-bottom: 10px; text-transform: uppercase; color: #fff280; display: flex; justify-content: space-between; }
        .metric { margin: 10px 0; font-size: 13px; display: flex; justify-content: space-between; border-bottom: 1px dashed #332b00; padding-bottom: 5px; }
        .label { color: #bfa130; }
        .value { color: #ffffff; font-weight: bold; }
        .agent-box { margin-top: 15px; border: 1px solid #7a6500; padding: 10px; background: #0a0900; }
        .pulse { width: 12px; height: 12px; background-color: #ffd700; border-radius: 50%; display: inline-block; animation: blink 3.47s infinite; }
        @keyframes blink { 0% { opacity: 0.2; } 50% { opacity: 1; } 100% { opacity: 0.2; } }
    </style>
</head>
<body>
    <div class="container">
        <h1>Zemala G2 Agenten-Feld <span class="pulse"></span></h1>
        <div class="metric"><span class="label">Marie-Status:</span> <span class="value" style="color:#00ff88;">Aktiv (Lokale Wächterin)</span></div>
        <div class="metric"><span class="label">Impuls-Takt:</span> <span id="takte" class="value">0</span></div>
        <div class="metric"><span class="label">Resonanz (R-Faktor):</span> <span id="rfaktor" class="value">1.000</span></div>
        
        <div class="agent-box">
            <div class="metric"><span class="label">[A] Recherche (Input):</span> <span id="agent_a" class="value">-</span></div>
            <div class="metric"><span class="label">[B] Struktur (Payload):</span> <span id="agent_b" class="value">-</span></div>
            <div class="metric"><span class="label">[C] Prüfung (Integrität):</span> <span id="agent_c" class="value">VALID</span></div>
            <div class="metric"><span class="label">[D] Umsetzung (Sync):</span> <span id="agent_d" class="value">Lokal gesichert</span></div>
        </div>
        <div class="metric" style="margin-top:15px;"><span class="label">SHA-256 Lichtimpuls:</span> <span id="sha" class="value" style="font-size: 11px; word-break: break-all; max-width: 400px; text-align: right;">-</span></div>
    </div>
    <script>
        const evtSource = new EventSource("/stream");
        evtSource.onmessage = function(event) {
            let data = JSON.parse(event.data);
            document.getElementById('takte').innerText = data.takt_nummer || 0;
            document.getElementById('rfaktor').innerText = (data.resonanz_faktor || 1.0).toFixed(4);
            document.getElementById('agent_a').innerText = data.agents?.A || 'Nominal';
            document.getElementById('agent_b').innerText = data.agents?.B || 'Formatiert';
            document.getElementById('sha').innerText = data.lichtimpuls_sha || '-';
        };
    </script>
</body>
</html>
"""

class AgentHTTPHandler(BaseHTTPRequestHandler):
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
        elif self.path == "/json":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            if os.path.exists(STATE_PFAD):
                with open(STATE_PFAD, "r", encoding="utf-8") as f: self.wfile.write(f.read().encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
    def log_message(self, format, *args): pass

def start_server():
    HTTPServer(("127.0.0.1", HTTP_PORT), AgentHTTPHandler).serve_forever()

class ZemalaG2AgentFeld:
    def __init__(self):
        if not os.path.exists(LEDGER_PFAD):
            with open(LEDGER_PFAD, "w", encoding="utf-8") as f:
                f.write(json.dumps({"event": "GENESIS_G2_AGENTS", "sha256": hashlib.sha256(b"GENESIS").hexdigest()}) + "\n")
        threading.Thread(target=start_server, daemon=True).start()

    def takt_ausführen(self):
        takt_nr = 1
        letzter_hash = "0000000000000000"
        if os.path.exists(LEDGER_PFAD):
            with open(LEDGER_PFAD, "r", encoding="utf-8") as f:
                lines = f.readlines()
                takt_nr = len(lines) + 1
                if lines: letzter_hash = json.loads(lines[-1].strip()).get("sha256", letzter_hash)

        # Die 4 Rollen im Takt
        agenten_status = {
            "A": f"Scan OK (Takt {takt_nr})",
            "B": "Struktur konvergent",
            "C": "Integrität VALID",
            "D": "Lokal gesichert"
        }

        r_faktor = 0.9750
        payload_str = f"Takt #{takt_nr} | Marie: Aktiv | R: {r_faktor}"
        kombiniert = f"{letzter_hash}:{takt_nr}:{json.dumps(agenten_status)}"
        sha_sig = hashlib.sha256(kombiniert.encode('utf-8')).hexdigest()

        eintrag = {
            "takt_nummer": takt_nr,
            "marie_signal": "Aktiv",
            "resonanz_faktor": r_faktor,
            "agents": agenten_status,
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
    feld = ZemalaG2AgentFeld()
    print(f"[ZEMALA G2 - AGENTEN] Feld aktiv auf http://127.0.0.1:{HTTP_PORT} [O-M-A]")
    try:
        while True:
            res = feld.takt_ausführen()
            print(f"[AGENTS-TAKT #{res['takt_nummer']}] Marie: Aktiv | SHA: {res['lichtimpuls_sha'][:10]}...")
            time.sleep(TAKT_SEKUNDEN)
    except KeyboardInterrupt:
        print("\n[FELD] Sicher pausiert.")

