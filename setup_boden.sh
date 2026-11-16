#!/data/data/com.termux/files/usr/bin/bash
set -e
echo "=== ZEMALA BODEN SETUP ==="
pkg update -y
pkg install python -y
pip install --upgrade pip
pip install flask requests

BASE=~/zemala-gold-v1
mkdir -p $BASE/inbox $BASE/outbox
cd $BASE

cat > app.py <<'PY'
import os, json, time, hashlib
from datetime import datetime
from pathlib import Path
import requests
from flask import Flask, request, jsonify, render_template_string

BASE = Path.home() / "zemala-gold-v1"
INBOX = BASE / "inbox"
OUTBOX = BASE / "outbox"
LEDGER = BASE / "ledger.jsonl"
INBOX.mkdir(exist_ok=True)
OUTBOX.mkdir(exist_ok=True)

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3.2:3b-instruct-q4_K_M"
TIMEOUT = 300

app = Flask(__name__)

HTML = """
<!doctype html><title>ZEMALA Boden</title>
<meta name=viewport content="width=device-width,initial-scale=1">
<style>body{font-family:system-ui;max-width:700px;margin:20px auto;padding:10px}#log{border:1px solid #003366;min-height:300px;max-height:60vh;overflow:auto;padding:10px;font-size:14px;white-space:pre-wrap}button{background:#0A2A5A;color:white;border:0;padding:10px 18px;border-radius:6px}input{width:68%;padding:10px;border:1px solid #ccc;border-radius:6px}.hash{font-family:monospace;font-size:11px;color:#888}</style>
<h3>ZEMALA Marie Boden (5001)</h3>
<div id=log></div>
<div style="margin-top:10px"><input id=q placeholder="kurz! Logiksamen, nicht Roman"><button onclick="send()">Vollzug</button> <button onclick="load()">Reload</button></div>
<script>
async function load(){let r=await fetch('/ledger');let j=await r.json();let el=document.getElementById('log');el.innerHTML=j.map(e=>`<div style="border-bottom:1px solid #eee;padding:6px 0"><b>Du:</b> ${e.input}<br><b>Marie:</b> ${e.output||'pending...'}<br><span class=hash>${e.hash.slice(0,16)} | ${e.metrics?.total_time_ms||0}ms | ${e.metrics?.tps||0} tok/s | ${e.status}</span></div>`).join('');el.scrollTop=el.scrollHeight}
async function send(){let q=document.getElementById('q');if(!q.value)return;await fetch('/chat/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:q.value})});q.value='';load()}
load();setInterval(load,3000);
</script>
"""

def sha256(s): return hashlib.sha256(s.encode()).hexdigest()
def last_hash():
    if not LEDGER.exists(): return "0"*64
    try: return json.loads(list(open(LEDGER))[-1]).get("hash","0"*64)
    except: return "0"*64

def ledger_append(entry):
    with open(LEDGER,"a") as f: f.write(json.dumps(entry,ensure_ascii=False)+"\n")

@app.route("/")
def index(): return render_template_string(HTML)
@app.route("/ledger")
def ledger():
    if not LEDGER.exists(): return jsonify([])
    lines=[json.loads(l) for l in open(LEDGER) if l.strip()]
    return jsonify(lines[-50:])
@app.route("/chat/ask", methods=["POST"])
def ask():
    prompt=request.get_json().get("prompt","").strip()
    if not prompt: return jsonify({"error":"leer"}),400
    ts=datetime.now().isoformat()
    prev=last_hash()
    job_id=datetime.now().strftime("%Y%m%d_%H%M%S_")+sha256(prompt)[:6]
    (INBOX/f"{job_id}.json").write_text(json.dumps({"id":job_id,"ts":ts,"input":prompt,"prevHash":prev},ensure_ascii=False))
    pending={"id":job_id,"ts":ts,"input":prompt,"output":"","hash":sha256(prev+prompt+ts)[:16]+"_pending","prevHash":prev,"model":MODEL,"status":"pending","metrics":{}}
    ledger_append(pending)
    try:
        t0=time.time()
        r=requests.post(OLLAMA_URL, json={"model":MODEL,"prompt":f"Antworte kurz strukturiert in max 150 Tokens. Frage: {prompt}","options":{"num_ctx":1024,"num_predict":150},"stream":False}, timeout=TIMEOUT)
        t1=time.time()
        out=r.json().get("response","")
        metrics={"total_time_ms":int((t1-t0)*1000),"tps":round(r.json().get("eval_count",0)/(r.json().get("eval_duration",1)/1e9),2) if r.json().get("eval_duration") else 0}
        final=sha256(prev+prompt+out)
        entry={"id":job_id,"ts":ts,"input":prompt,"output":out,"hash":final,"prevHash":prev,"model":MODEL,"status":"ok","metrics":metrics}
        ledger_append(entry)
        (OUTBOX/f"{job_id}.json").write_text(json.dumps(entry,ensure_ascii=False,indent=2))
        (INBOX/f"{job_id}.json").unlink(missing_ok=True)
        return jsonify(entry)
    except Exception as e:
        err=str(e)[:200]
        entry={"id":job_id,"ts":ts,"input":prompt,"output":f"Error: {err}","hash":"undefined","prevHash":prev,"model":MODEL,"status":"error","metrics":{"error":err}}
        ledger_append(entry)
        return jsonify(entry)

if __name__=="__main__":
    print("BODEN READY: inbox/outbox/ledger - Modell egal - http://127.0.0.1:5001")
    app.run(host="127.0.0.1",port=5001,debug=False)
PY

chmod +x app.py
echo "=== FERTIG ==="
echo "Starte jetzt in 2 Termux Sessions:"
echo "1: ollama serve"
echo "2: cd ~/zemala-gold-v1 && python app.py"
