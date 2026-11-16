#!/usr/bin/env python3
import os
import sys
import json
import hashlib
from datetime import datetime

LEDGER_FILE = "ledger.jsonl"

def print_banner():
    print("\n" + "=" * 60)
    print(" 🟢 ZEMALA PERSONAL AI COCKPIT [LEVEL 100]")
    print(" Hardware Gnosis: Snapdragon 888 | Cadence: 3.47s")
    print("=" * 60)

def check_ledger():
    if not os.path.exists(LEDGER_FILE):
        return 0
    with open(LEDGER_FILE, "r") as f:
        return len(f.readlines())

def log_intent(intent_text):
    timestamp = datetime.utcnow().isoformat() + "Z"
    record = {
        "timestamp": timestamp,
        "intent": intent_text,
        "conductor": "ALEXANDER GEORG ROSSA",
        "status": "PASS"
    }
    raw_data = json.dumps(record, sort_keys=True)
    sha_seal = hashlib.sha256(raw_data.encode()).hexdigest()
    record["sha256_seal"] = sha_seal
    
    with open(LEDGER_FILE, "a") as f:
        f.write(json.dumps(record) + "\n")
    print(f"\n[+] Intention versiegelt.")
    print(f"[+] SHA-256 Siegel: {sha_seal}")

def main():
    print_banner()
    while True:
        entries = check_ledger()
        print(f"\n[Status] Ledger Einträge: {entries}")
        print(" [1] Intention eingeben & kryptografisch versiegeln")
        print(" [2] Letzte Ledger-Einträge anzeigen")
        print(" [3] Exit")
        
        choice = input("\nDirigent, wähle Befehl [1-3]: ").strip()
        
        if choice == "1":
            intent = input("Gib deine Intention / den Befehl ein: ").strip()
            if intent:
                log_intent(intent)
        elif choice == "2":
            if os.path.exists(LEDGER_FILE):
                print("\n--- LEDGER AUSZUG (LETZTE 5) ---")
                with open(LEDGER_FILE, "r") as f:
                    lines = f.readlines()
                    for line in lines[-5:]:
                        data = json.loads(line.strip())
                        print(f"[{data['timestamp']}] {data['intent']} (Seal: {data.get('sha256_seal', 'N/A')[:12]}...)")
            else:
                print("\n[-] Kein Ledger vorhanden.")
        elif choice == "3":
            print("\nZemala Cockpit getrennt. Frequenz gehalten.")
            print("O-M-A. 🕉️")
            break
        else:
            print("\n[-] Ungültige Eingabe.")

if __name__ == "__main__":
    main()
