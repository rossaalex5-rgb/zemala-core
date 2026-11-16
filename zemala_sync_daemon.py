import time
import json
import hashlib
import os
import urllib.request
import urllib.error
from datetime import datetime, timezone

LEDGER_FILE = "clean_ledger.jsonl"
SYNC_INTERVAL = 3.47  # seconds (ZEMALA temporal heartbeat)
NODE_URL = "http://localhost:8080/verify"
LOG_FILE = "zemala_sync_daemon.log"

def log_event(level, message):
    timestamp = datetime.now(timezone.utc).isoformat()
    log_entry = f"[{timestamp}] [{level}] {message}"
    print(log_entry)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_entry + "\n")
    except Exception:
        pass

def verify_local_ledger():
    if not os.path.exists(LEDGER_FILE):
        return False, "Ledger file missing."
    entries = []
    with open(LEDGER_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                entries.append(json.loads(line.strip()))
    
    expected_prev = "0" * 64
    for i, block in enumerate(entries):
        if block["index"] != i or block["previous_hash"] != expected_prev:
            return False, f"Chain break at block {i}"
        block_data = {
            "index": block["index"],
            "timestamp": block["timestamp"],
            "previous_hash": block["previous_hash"],
            "payload": block["payload"]
        }
        computed = hashlib.sha256(json.dumps(block_data, sort_keys=True).encode("utf-8")).hexdigest()
        if computed != block["hash"]:
            return False, f"Hash mismatch at block {i}"
        expected_prev = computed
    return True, f"Ledger verified ({len(entries)} blocks)."

def sync_loop():
    log_event("INFO", "ZEMALA Autonomous Sync Daemon initialized (Interval: 3.47s).")
    consecutive_errors = 0

    try:
        while True:
            ok, msg = verify_local_ledger()
            if not ok:
                log_event("ERROR", f"Integrity check failed: {msg}")
                consecutive_errors += 1
            else:
                try:
                    req = urllib.request.urlopen(NODE_URL, timeout=2)
                    data = json.loads(req.read().decode("utf-8"))
                    if data.get("status") == "VALID":
                        log_event("SYNC", f"Node transmission healthy. Blocks: {data.get('total_blocks')}")
                        consecutive_errors = 0
                    else:
                        log_event("WARN", f"Node status warning: {data}")
                        consecutive_errors += 1
                except urllib.error.URLError as e:
                    log_event("WARN", f"Transmission retry - node offline or unreachable ({e}).")
                    consecutive_errors += 1

            sleep_time = SYNC_INTERVAL * (2 ** min(consecutive_errors, 4)) if consecutive_errors > 0 else SYNC_INTERVAL
            time.sleep(sleep_time)

    except KeyboardInterrupt:
        log_event("INFO", "Sync Daemon terminated by user.")

if __name__ == "__main__":
    sync_loop()
