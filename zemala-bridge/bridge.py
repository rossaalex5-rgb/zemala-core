from flask import Flask, request, jsonify
import os, json, hashlib
from datetime import datetime, timezone

app = Flask(__name__)
BASE = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE, "storage", "state.json")
LEDGER_FILE = os.path.join(BASE, "storage", "bridge-ledger.jsonl")

os.makedirs(os.path.join(BASE, "storage"), exist_ok=True)

def load_state():
    if not os.path.exists(STATE_FILE):
        return {}
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except Exception:
            return {}

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

def sha256(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def emit_ledger(event_type, payload):
    entry = {
        "type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "payload": payload,
        "sha256": sha256({"t": event_type, "p": payload}),
    }
    with open(LEDGER_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry

@app.route("/verify_state", methods=["POST"])
def verify_state():
    data = request.get_json(force=True, silent=True) or {}
    expected = data.get("expected", {})
    current = load_state()

    ok = True
    mismatches = {}
    for k, v in expected.items():
        if current.get(k) != v:
            ok = False
            mismatches[k] = {"current": current.get(k), "expected": v}

    entry = emit_ledger("verifystate", {
        "expected": expected,
        "current": current,
        "ok": ok,
        "mismatches": mismatches,
    })
    return jsonify({"ok": ok, "mismatches": mismatches, "ledger": entry})

@app.route("/read_state", methods=["GET", "POST"])
def read_state():
    state = load_state()
    entry = emit_ledger("readstate", {"state": state})
    return jsonify({"state": state, "ledger": entry})

@app.route("/emitledgerevent", methods=["POST"])
def emitledgerevent_route():
    data = request.get_json(force=True, silent=True) or {}
    label = data.get("label", "event")
    payload = data.get("data", {})
    entry = emit_ledger(label, payload)
    return jsonify({"ledger": entry})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8080, debug=False)
