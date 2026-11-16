import json, hashlib, requests, os, subprocess, time
from pathlib import Path
from datetime import datetime
from flask import Flask, request, jsonify

# Konfiguration Stufe 100
PORT_HMI, PORT_OLLAMA = 9876, 11999
BASE = Path(os.environ.get("Z_BASE", "/data/data/com.termux/files/home/z-nova"))
CHRONIK = BASE / "_chronik.jsonl"
MODEL = "llama3.2:1b"

app = Flask(__name__)

def versiegeln(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()

@app.route("/")
def index():
    return f"""
    <body style='background:#000;color:gold;font-family:monospace;padding:20px;'>
    <h1>ZEMALA NOVA V3: AKTIV</h1>
    <p>Status: <b style='color:gold'>ALPHA-STABIL GOLD</b></p>
    <p>Hardware: Snapdragon 888 (Hardware-Gnosis)</p>
    <p>Ledger: {CHRONIK}</p>
    <hr style='border:1px solid gold'>
    <p><i>Bereit für den administrativen Vollzug (Montag-Dossier).</i></p>
    </body>
    """

@app.route("/puls", methods=["POST"])
def puls():
    prompt = request.json.get("prompt", "")
    ts = datetime.now().isoformat()
    try:
        r = requests.post(f"http://127.0.0.1:{PORT_OLLAMA}/api/generate", 
                          json={"model": MODEL, "prompt": prompt, "stream": False}, 
                          timeout=120)
        antwort = r.json().get("response", "")
        event = {"ts": ts, "in": prompt, "out": antwort, 
                 "hash": versiegeln({"ts": ts, "in": prompt, "out": antwort})}
        with open(CHRONIK, "a") as f:
            f.write(json.dumps(event) + "\n")
        return jsonify({"status": "VERSIEGELT", "event": event})
    except Exception as e:
        return jsonify({"status": "DRIFT_ERROR", "msg": str(e)})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=PORT_HMI)
