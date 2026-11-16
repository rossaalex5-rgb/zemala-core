#!/usr/bin/env python3
import time, os, json

LOG_TARGET = "./_zemala_master_status.json"

def aggregate_loop():
    print("[ZEMALA AGGREGATOR] Starte Prozess-Kompression [O-M-A]")
    while True:
        try:
            # Workspace-Zustand erfassen
            py_files = [f for f in os.listdir(".") if f.endswith(".py")]
            jsonl_files = [f for f in os.listdir(".") if f.endswith(".jsonl")]
            
            status_data = {
                "timestamp": time.time(),
                "aktive_py_skripte": len(py_files),
                "aktive_ledger": len(jsonl_files),
                "system_status": "KOHÄRENT_STUFE_100"
            }
            
            with open(LOG_TARGET, "w", encoding="utf-8") as f:
                json.dump(status_data, f, indent=2)
                
            time.sleep(3.47)
        except KeyboardInterrupt:
            print("\n[AGGREGATOR] Feld gesichert. O-M-A. 🕉️")
            break

if __name__ == "__main__":
    aggregate_loop()
