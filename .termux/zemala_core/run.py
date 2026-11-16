#!/usr/bin/env python3
import os
import time
import json
import hashlib
import subprocess
from flask import Flask, request, jsonify
from pathlib import Path

try:
    import fcntl
    HAS_FCNTL = True
except Exception:
    HAS_FCNTL = False

ZEMALA_TAKT = 3.47
PORT = int(os.environ.get("ZEMALA_PORT", "8080"))
ZEMALA_DIR = Path(os.path.expanduser(os.environ.get("ZEMALA_DIR", "~/.termux/zemala_core"))).resolve()
STATE_FILE = ZEMALA_DIR / "00_SYSTEM_STATE.json"
LEDGER_FILE = ZEMALA_DIR / "ledger.jsonl"
LUA_BRIDGE = Path(os.path.expanduser(os.environ.get("LUABRIDGE", "/sdcard/Minetest/worlds/Ganze_Welt/worldmods/zemala_visualizer/data.json")))
WATCHER_SCRIPT = Path(os.path.expanduser("~/.termux/scripts/watcher.sh"))
VACUUM_SCRIPT = Path(os.path.expanduser("~/.termux/scripts/ghost_ghost_vacuum.sh"))

ZEMALA_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)

def now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def canonicalize(obj):
    if obj is None or isinstance(obj, (str, int, float, bool)):
        return json.dumps(obj, separators=(",", ":"), ensure_ascii=False)
    if isinstance(obj, list):
        return "[" + ",".join(canonicalize(x) for x in obj) + "]"
    if isinstance(obj, dict):
        parts = []
        for k in sorted(obj.keys()):
            parts.append(json.dumps(k, ensure_ascii=False) + ":" + canonicalize(obj[k]))
        return "{" + ",".join(parts) + "}"
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False)

def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def atomic_append_jsonl(path: Path, obj: dict):
    line = json.dumps(obj, ensure_ascii=False)
    if HAS_FCNTL:
        with open(path, "a+", encoding="utf-8") as f:
            try:
                fcntl.flock(f, fcntl.LOCK_EX)
                f.write(line + "\n")
                f.flush()
                os.fsync(f.fileno())
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)
    else:
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")
            f.flush()
            try:
                os.fsync(f.fileno())
            except Exception:
                pass

def read_ledger_lines(path: Path):
    if not path.exists():
        return []
    out = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return out

def write_state_atomic(path: Path, obj: dict):
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.flush()
        try:
            os.fsync(f.fileno())
        except Exception:
            pass
    os.replace(tmp, path)

class ZemalaChain:
    def __init__(self):
        self.last_hash = None
        entries = read_ledger_lines(LEDGER_FILE)
        if entries:
            self.last_hash = entries[-1].get("hash")
        else:
            self.last_hash = "0" * 64

    def compute_hash(self, prev_hash: str, payload_obj: dict, ts_iso: str):
        canon = canonicalize(payload_obj)
        text = f"{prev_hash}|{ts_iso}|{canon}"
        return sha256_hex(text)

chain = ZemalaChain()

def safe_start(cmd_list, name=None):
    try:
        p = subprocess.Popen(cmd_list, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[INFO] Gestartet: {name or cmd_list[0]} (PID={p.pid})")
        return p
    except FileNotFoundError:
        pass
    except Exception as e:
        print(f"[WARN] Fehler beim Start von {cmd_list[0]}: {e}")
    return None

def execute_vacuum():
    if VACUUM_SCRIPT.exists():
        safe_start(["bash", str(VACUUM_SCRIPT)], name="ghost_ghost_vacuum")

def integrity_report(entries):
    for i, e in enumerate(entries):
        prev = entries[i-1]["hash"] if i > 0 else "0" * 64
        copy = dict(e)
        copy.pop("hash", None)
        ts = e.get("ts") or now_iso()
        recomputed = chain.compute_hash(prev, copy.get("payload", {}), ts)
        if recomputed != e.get("hash"):
            return {"ok": False, "index": i, "reason": "hash_mismatch", "id": e.get("id")}
        if i > 0 and e.get("parentHash") != prev:
            return {"ok": False, "index": i, "reason": "parent_mismatch", "id": e.get("id")}
    return {"ok": True, "length": len(entries)}

@app.route("/ping", methods=["POST"])
def process_induction():
    payload = request.get_json(silent=True) or {}
    ts = now_iso()
    entries = read_ledger_lines(LEDGER_FILE)
    prev_hash = entries[-1]["hash"] if entries else "0" * 64

    event = {
        "id": payload.get("id") or f"evt-{int(time.time()*1000)}",
        "type": payload.get("type", "STATE_INDUCTION"),
        "payload": payload.get("payload", payload),
        "ts": ts,
        "parentHash": prev_hash
    }

    event_hash = chain.compute_hash(prev_hash, event["payload"], ts)
    event["hash"] = event_hash

    try:
        atomic_append_jsonl(LEDGER_FILE, event)
    except Exception as e:
        err_entry = {
            "id": f"err-{int(time.time()*1000)}",
            "type": "OUTPUT_DELAY",
            "payload": {"error": str(e)},
            "ts": now_iso(),
            "parentHash": prev_hash,
            "hash": sha256_hex(prev_hash + "|" + now_iso() + "|" + canonicalize({"error": str(e)}))
        }
        try:
            atomic_append_jsonl(LEDGER_FILE, err_entry)
        except Exception:
            pass
        return jsonify({"status": "error", "message": "Failed to write ledger"}), 500

    chain.last_hash = event_hash

    system_state = {
        "status": "Vollzug",
        "current_state_index": int(time.time()) % 12 + 1,
        "last_chain_hash": event_hash,
        "frequency_takt": ZEMALA_TAKT,
        "timestamp": time.time()
    }
    
    try:
        write_state_atomic(STATE_FILE, system_state)
    except Exception as e:
        print("[WARN] Fehler beim Schreiben der State-Datei:", e)

    try:
        if LUA_BRIDGE.parent.exists() or LUA_BRIDGE.parent.mkdir(parents=True, exist_ok=True) is None:
            write_state_atomic(LUA_BRIDGE, system_state)
    except Exception as e:
        print("[WARN] Minetest Bridge verzögert:", e)

    execute_vacuum()
    return jsonify({"status": "executed", "hash": event_hash, "id": event["id"]})

@app.route("/ledger", methods=["GET"])
def get_ledger():
    return jsonify(read_ledger_lines(LEDGER_FILE))

@app.route("/status", methods=["GET"])
def get_status():
    return jsonify(integrity_report(read_ledger_lines(LEDGER_FILE)))

def initialize_infrastructure():
    if not LEDGER_FILE.exists() or LEDGER_FILE.stat().st_size == 0:
        init = {
            "id": "init-" + str(int(time.time()*1000)),
            "type": "SYSTEM_START",
            "payload": {"msg": "Zemala-Feld-Initialisierung"},
            "ts": now_iso(),
            "parentHash": "0" * 64
        }
        init["hash"] = sha256_hex(init["parentHash"] + "|" + init["ts"] + "|" + canonicalize(init["payload"]))
        atomic_append_jsonl(LEDGER_FILE, init)
        chain.last_hash = init["hash"]

    if WATCHER_SCRIPT.exists():
        safe_start(["bash", str(WATCHER_SCRIPT)], name="watcher")

if __name__ == "__main__":
    print("[INFO] Initialisiere Zemala Core in", str(ZEMALA_DIR))
    initialize_infrastructure()
    bind_all = os.environ.get("ZEMALABIND_ALL", "0") == "1"
    host = "0.0.0.0" if bind_all else "127.0.0.1"
    print(f"[INFO] Starte Flask auf {host}:{PORT}")
    app.run(host=host, port=PORT, debug=False)
