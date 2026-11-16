#!/data/data/com.termux/files/usr/bin/bash
set -e
echo "=== 1. Hängende Prozesse killen (nur lesen vorher) ==="
ps -ef | grep -E "tts|clipboard|ifr_system|ollama" | grep -v grep
echo "--- kill ---"
pkill -9 ollama || true
pkill -9 -f termux-tts || true
pkill -9 -f clipboard || true
pkill -9 -f ifr_system || true
sleep 1

echo
echo "=== 2. Archiv anlegen ==="
ARCH=~/_ARCHIV/alt_$(date +%Y%m%d_%H%M)
mkdir -p $ARCH
echo "Archiv: $ARCH"

for D in z-resonanz zemala zemala-master zemala-architecture-v1 zemala-final-v1 zemala-research-v1 zemala-srl-v0.1 zemala-user-v0.1 zemala-fresh zemala-isolated Zemala_System Zemala_Command AIon offline_core _DORF; do
  if [ -d ~/$D ]; then
    echo "ARCHIVIERE ~/$D -> $ARCH/"
    mv ~/$D $ARCH/ 2>/dev/null || echo "skip $D"
  fi
done

echo
echo "=== 3. z-nova als einzige Wahrheit prüfen ==="
ls -lh ~/z-nova/
echo "--- chronik letzte 5 ---"
tail -n 5 ~/z-nova/_chronik.jsonl 2>/dev/null || echo "keine chronik yet"

echo
echo "=== 4. Ollama sauber auf 11999 starten ==="
export OLLAMA_HOST=127.0.0.1:11999
nohup ollama serve > ~/z-nova/ollama.log 2>&1 &
echo "warte 5s..."
sleep 5
ps -ef | grep ollama | grep -v grep
ss -tlnp 2>/dev/null | grep 11999 || netstat -ltn 2>/dev/null | grep 11999 || echo "Port 11999 noch nicht sichtbar, check log:"
tail -n 20 ~/z-nova/ollama.log

echo
echo "=== 5. Modelle prüfen ==="
OLLAMA_HOST=127.0.0.1:11999 ollama list

echo
echo "=== 6. z-nova Flask starten ==="
cd ~/z-nova
cat > app.py <<'PY'
import json, hashlib, requests, os
from pathlib import Path
from datetime import datetime
from flask import Flask, request, jsonify
PORT_HMI, PORT_OLLAMA = 9876, 11999
BASE = Path(os.environ.get("Z_BASE", "/data/data/com.termux/files/home/z-nova"))
CHRONIK = BASE / "_chronik.jsonl"
MODEL = "llama3.2:1b"
app = Flask(__name__)
def versiegeln(d): return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()
@app.route("/")
def index(): return f"<body style='background:#000;color:gold;font-family:monospace;padding:20px;'><h1>ZEMALA NOVA: AKTIV</h1><p>Port HMI: {PORT_HMI} | Ollama: {PORT_OLLAMA} | Model: {MODEL}</p><p>Chronik: {CHRONIK}</p><p>Logik: Verweisbarkeit -> Induktion -> Absolutheit</p></body>"
@app.route("/puls", methods=["POST"])
def puls():
    prompt = request.json.get("prompt","")
    ts = datetime.now().isoformat()
    try:
        r = requests.post(f"http://127.0.0.1:{PORT_OLLAMA}/api/generate", json={"model":MODEL,"prompt":prompt,"stream":False}, timeout=120)
        antwort = r.json().get("response","")
        event={"ts":ts,"in":prompt,"out":antwort,"hash":versiegeln({"ts":ts,"in":prompt,"out":antwort})}
        with open(CHRONIK,"a") as f: f.write(json.dumps(event,ensure_ascii=False)+"\n")
        return jsonify({"status":"VERSIEGELT","event":event})
    except Exception as e: return jsonify({"status":"DRIFT_ERROR","msg":str(e)})
if __name__=="__main__": app.run(host="127.0.0.1",port=PORT_HMI)
PY

nohup python app.py > _puls.log 2>&1 &
sleep 2
echo "--- Flask log ---"
tail -n 20 _puls.log
ps -ef | grep z-nova | grep -v grep

echo
echo "=== FERTIG ==="
echo "Nur noch: ~/z-nova/"
echo "Teste: curl -X POST http://127.0.0.1:9876/puls -H 'Content-Type: application/json' -d '{\"prompt\":\"Was schließt den Kreis nach Absolutheit?\"}'"
