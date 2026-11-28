#!/usr/bin/env python3
"""
ZEMALA Permanent Status Hook
Verifies and reports the final GOLD status marker of the system.
"""
import json
import pathlib

STATUS_FILE = pathlib.Path("ZEMALA_FINAL_GOLD_STATUS.json")

def check_status_marker():
    if not STATUS_FILE.exists():
        print("❌ [HOOK] Status marker file missing!")
        return False
    data = json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    print("🌟 [ZEMALA PERMANENT HOOK] System Status:", data.get("status"))
    print("📋 Pipeline:", data.get("pipeline"))
    print("🧪 Integration Tests:", data.get("integration_tests"))
    print("🔥 Load Test:", data.get("load_test"))
    print("📌 Note:", data.get("note"))
    return data.get("status") == "GOLD"

if __name__ == "__main__":
    check_status_marker()
