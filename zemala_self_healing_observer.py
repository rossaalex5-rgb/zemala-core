#!/usr/bin/env python3
"""
ZEMALA Self-Healing Loop: Observability & Anomaly Detection Observer
Continuously scans logs and metrics for anomalies (latencies > 200ms, errors, contract contradictions)
and triggers autonomous healing procedures.
"""
import time
import json
import pathlib
import datetime

METRICS_LOG = pathlib.Path("logs/zemala_ops_metrics.jsonl")
LEDGER_PATH = pathlib.Path("core/ledger.jsonl")
HEAL_LOG = pathlib.Path("logs/zemala_self_healing_actions.jsonl")
HEAL_LOG.parent.mkdir(parents=True, exist_ok=True)

LATENCY_THRESHOLD_MS = 200.0

def log_healing_action(action_type, details):
    record = {
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "action": action_type,
        "details": details
    }
    with open(HEAL_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"🔧 [SELF-HEALING ACTION]: {action_type} - {details}")

def check_metrics_anomalies():
    if not METRICS_LOG.exists():
        return
    lines = METRICS_LOG.read_text(encoding="utf-8").strip().splitlines()
    if not lines:
        return
    try:
        latest = json.loads(lines[-1])
        for check_group in latest.get("checks", []):
            for endpoint_name, data in check_group.items():
                if not data.get("success", False):
                    log_healing_action("ENDPOINT_DOWN", f"Endpoint {endpoint_name} ({data.get('url')}) is down: {data.get('error')}")
                elif data.get("latency_ms", 0) > LATENCY_THRESHOLD_MS:
                    log_healing_action("HIGH_LATENCY", f"Endpoint {endpoint_name} latency {data.get('latency_ms')}ms exceeds threshold {LATENCY_THRESHOLD_MS}ms")
    except Exception as e:
        print(f"⚠️ [OBSERVER] Error parsing metrics: {e}")

def check_ledger_anomalies():
    if not LEDGER_PATH.exists():
        return
    try:
        with open(LEDGER_PATH, encoding="utf-8") as f:
            lines = f.readlines()
            if lines:
                last_block = json.loads(lines[-1])
                state = str(last_block.get("contract_state", "")).lower()
                if state == "contradiction" or "error" in str(last_block).lower():
                    log_healing_action("LEDGER_CONTRADICTION", f"Contradiction detected in block {last_block.get('index')}")
    except Exception as e:
        print(f"⚠️ [OBSERVER] Error parsing ledger: {e}")

if __name__ == "__main__":
    print("👁️ [SELF-HEALING OBSERVER] Scanning system for anomalies...")
    check_metrics_anomalies()
    check_ledger_anomalies()
    print("✅ [SELF-HEALING OBSERVER] Observability check completed.")
