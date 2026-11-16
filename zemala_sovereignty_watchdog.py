import os
import json
import hashlib
import urllib.request
import urllib.error
from datetime import datetime, timezone

LEDGER_FILE = "clean_ledger.jsonl"
NODE_URL = "http://localhost:8080/verify"
REPORT_FILE = "zemala_sovereignty_audit.json"

def check_ledger_integrity():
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
    return True, f"Ledger valid ({len(entries)} blocks)."

def check_node_service():
    try:
        req = urllib.request.urlopen(NODE_URL, timeout=2)
        data = json.loads(req.read().decode("utf-8"))
        if data.get("status") == "VALID":
            return True, "Node service online and healthy."
        else:
            return False, f"Node service status invalid: {data}"
    except Exception as e:
        return False, f"Node service unreachable: {e}"

def check_cloud_isolation():
    forbidden_vars = ["OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY"]
    found = [v for v in forbidden_vars if os.environ.get(v)]
    if found:
        return False, f"Cloud isolation breach! Forbidden API keys detected in environment: {found}"
    return True, "Cloud isolation verified (No external API keys in environment)."

def run_audit():
    timestamp = datetime.now(timezone.utc).isoformat()
    ledger_ok, ledger_msg = check_ledger_integrity()
    node_ok, node_msg = check_node_service()
    cloud_ok, cloud_msg = check_cloud_isolation()

    sovereign_compliant = ledger_ok and cloud_ok

    report = {
        "timestamp": timestamp,
        "sovereign_compliant": sovereign_compliant,
        "checks": {
            "ledger_integrity": {"passed": ledger_ok, "message": ledger_msg},
            "node_service": {"passed": node_ok, "message": node_msg},
            "cloud_isolation": {"passed": cloud_ok, "message": cloud_msg}
        }
    }

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"=== ZEMALA Sovereignty Audit Report [{timestamp}] ===")
    print(f"Status: {'COMPLIANT' if sovereign_compliant else 'NON-COMPLIANT'}")
    print(f" - Ledger Integrity: {'✔' if ledger_ok else '❌'} {ledger_msg}")
    print(f" - Node Service:     {'✔' if node_ok else '❌'} {node_msg}")
    print(f" - Cloud Isolation:  {'✔' if cloud_ok else '❌'} {cloud_msg}")
    return sovereign_compliant

if __name__ == "__main__":
    run_audit()
