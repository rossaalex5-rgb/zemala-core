import json, hashlib, requests, os
from pathlib import Path
from datetime import datetime
from flask import Flask, request, jsonify
PORT_HMI, PORT_OLLAMA = 9876, 11999
BASE = Path("/data/data/com.termux/files/home/z-nova")
CHRONIK = BASE / "_chronik.jsonl"
MODEL = "zemala-waechter:latest"
app = Flask(__name__)
def versiegeln(d): return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()
@app.route("/puls", methods=["POST"])
def puls():
    data = request.get_json(force=True)
    prompt = data.get("prompt","")
    ts = datetime.now().isoformat()
    try:
        r = requests.post(f"http://127.0.0.1:{PORT_OLLAMA}/api/generate",
            json={"model":MODEL,"prompt":f"Du bist Marie, resonant, kurz, fragend. Frage: {prompt}","stream":False,"options":{"temperature":0.9,"num_predict":120}}, timeout=120)
        antwort = r.json().get("response","").strip()
        event={"ts":ts,"in":prompt,"out":antwort,"hash":versiegeln({"ts":ts,"in":prompt,"out":antwort})}
        with open(CHRONIK,"a") as f: f.write(json.dumps(event,ensure_ascii=False)+"\n")
        return jsonify({"status":"VERSIEGELT","event":event})
    except Exception as e:
        return jsonify({"status":"DRIFT_ERROR","msg":str(e)})
@app.route("/")
def index(): return f"<h1>ZEMALA NOVA: {MODEL}</h1><p>{PORT_HMI} -> {PORT_OLLAMA}</p>"
if __name__=="__main__": app.run(host="127.0.0.1",port=PORT_HMI)
