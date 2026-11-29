#!/usr/bin/env python3
"""
ZEMALA Self-Healing Loop: Autonomous Error Diagnostician
Analyzes recorded anomalies and healing logs to determine root causes and prescribe fixes.
"""
import json
import pathlib
import datetime

HEAL_LOG = pathlib.Path("logs/zemala_self_healing_actions.jsonl")
DIAGNOSIS_LOG = pathlib.Path("logs/zemala_self_healing_diagnosis.jsonl")
DIAGNOSIS_LOG.parent.mkdir(parents=True, exist_ok=True)

def diagnose_anomalies():
    print("🔍 [DIAGNOSTICIAN] Analyzing anomaly logs for root causes...")
    if not HEAL_LOG.exists():
        print("ℹ️ [DIAGNOSTICIAN] No healing actions logged yet.")
        return
    
    lines = HEAL_LOG.read_text(encoding="utf-8").strip().splitlines()
    if not lines:
        print("ℹ️ [DIAGNOSTICIAN] Healing log is empty.")
        return
        
    diagnoses = []
    for line in lines:
        try:
            record = json.loads(line)
            action = record.get("action")
            details = record.get("details", "")
            
            diagnosis = {
                "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
                "action": action,
                "root_cause": "",
                "prescription": ""
            }
            
            if action == "ENDPOINT_DOWN":
                diagnosis["root_cause"] = "Process crash or port binding failure on target service."
                diagnosis["prescription"] = "Restart the corresponding background daemon via start_zemala.sh."
            elif action == "HIGH_LATENCY":
                diagnosis["root_cause"] = "Resource contention, high CPU load, or network buffer saturation."
                diagnosis["prescription"] = "Scale up process priority or cycle background services."
            elif action == "LEDGER_CONTRADICTION":
                diagnosis["root_cause"] = "Invalid payload or cryptographic mismatch in SSOT ledger chain."
                diagnosis["prescription"] = "Roll back to last valid anchor or prune malformed transaction block."
            else:
                diagnosis["root_cause"] = "Unknown system anomaly."
                diagnosis["prescription"] = "Perform full system health check via verify.sh."
                
            diagnoses.append(diagnosis)
        except Exception as e:
            print(f"⚠️ [DIAGNOSTICIAN] Error parsing record: {e}")
            
    with open(DIAGNOSIS_LOG, "a", encoding="utf-8") as f:
        for d in diagnoses:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
            print(f"🩺 [DIAGNOSIS]: Cause -> {d['root_cause']} | Fix -> {d['prescription']}")
            
    print("✅ [DIAGNOSTICIAN] Analysis completed.")

if __name__ == "__main__":
    diagnose_anomalies()
