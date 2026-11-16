import json
import hashlib
import os
from datetime import datetime, timezone

LEDGER_FILE = "clean_ledger.jsonl"

def execute_command(command_str):
    cmd = command_str.strip().lower()
    print(f"[VOICE CONTROL] Received command: '{cmd}'")

    if cmd == "verify":
        import verify_ledger
        return "Ledger verification executed successfully."
    elif cmd == "sync":
        import zemala_minetest_sync
        zemala_minetest_sync.sync_to_minetest()
        return "Minetest world states synchronized with ledger."
    elif cmd == "audit":
        import zemala_sovereignty_watchdog
        ok = zemala_sovereignty_watchdog.run_audit()
        return f"Sovereignty audit completed. Compliant: {ok}"
    elif cmd == "status":
        if os.path.exists(LEDGER_FILE):
            with open(LEDGER_FILE, "r", encoding="utf-8") as f:
                entries = [json.loads(line.strip()) for line in f if line.strip()]
            head = entries[-1] if entries else None
            return f"System Status: {len(entries)} blocks in ledger. Head Hash: {head['hash'][:16] if head else 'N/A'}"
        return "Ledger file not found."
    else:
        return f"Unknown command: '{cmd}'. Available: verify, sync, audit, status."

if __name__ == "__main__":
    print("=== ZEMALA Voice & Command Control Bridge ===")
    print("Type a command (verify, sync, audit, status) or 'exit':")
    while True:
        try:
            user_input = input("ZEMALA> ")
            if user_input.strip().lower() in ["exit", "quit"]:
                break
            if user_input.strip():
                result = execute_command(user_input)
                print(f"Result: {result}")
        except (KeyboardInterrupt, EOFError):
            break
    print("Voice Control Bridge closed.")
