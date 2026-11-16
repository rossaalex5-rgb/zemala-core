from flask import Flask, request, render_template, jsonify
import hashlib, json, os, subprocess, requests, uuid
from datetime import datetime, timezone

app = Flask(__name__)
BASE = os.path.dirname(__file__)
LEDGER = os.path.join(BASE, "storage", "ledger.jsonl")
REPORT_DIR = os.path.join(BASE, "storage", "reports")
OLLAMA_API = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b-instruct-q4_K_M"

os.makedirs(REPORT_DIR, exist_ok=True)

def create_hash(data):
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()

def trigger_voice(text):
    try:
        subprocess.run(["termux-tts-speak", text], check=True)
    except:
        pass

@app.route("/")
def index():
    return render_template("chat.html")

@app.route("/ask", methods=["POST"])
def ask():
    user_prompt = request.form.get("prompt")
    payload = {"model": MODEL_NAME, "prompt": user_prompt, "stream": False}
    try:
        r = requests.post(OLLAMA_API, json=payload, timeout=120)
        bot_res = r.json().get("response", "")
    except Exception as e:
        bot_res = f"Fehler: {e}"

    trigger_voice(bot_res)
    return jsonify({"response": bot_res})

@app.route("/event", methods=["POST"])
def create_event():
    title = request.form.get("title")
    content = request.form.get("content")
    event_id = "ZEM-" + datetime.now(timezone.utc).strftime("%Y%m%d") + "-" + uuid.uuid4().hex[:6]
    payload = {"title": title, "content": content}
    payload_hash = create_hash(payload)

    event = {
        "event_id": event_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "payload": payload,
        "sha256": payload_hash,
        "status": "validated"
    }

    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")

    trigger_voice(f"Ereignis {title} im Ledger versiegelt.")
    return jsonify(event)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
