#!/usr/bin/env python3
import os

print("--- ZEMALA WORKSPACE AUDIT ---")
for root, dirs, files in os.walk("."):
    for file in files:
        if file.endswith((".py", ".json", ".sh")):
            pfad = os.path.join(root, file)
            groesse = os.path.getsize(pfad)
            print(f"[GEFUNDEN] {pfad} ({groesse} Bytes)")

