#!/usr/bin/env python3
import json, urllib.request, sys, os

LAMA_URL = "http://127.0.0.1:8080/completion"
STATUS_FILE = "./_zemala_master_status.json"

def ask_system(prompt):
    context = "Kein Status verfügbar."
    if os.path.exists(STATUS_FILE):
        try:
            with open(STATUS_FILE, "r", encoding="utf-8") as f:
                context = f.read()
        except Exception:
            pass

    payload = {
        "prompt": f"ZEMALA-STATUS:\n{context}\n\nDIRIGENT FRAGT: {prompt}\nANTWORT:",
        "n_predict": 256,
        "temperature": 0.3
    }
    
    req = urllib.request.Request(
        LAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    
    try:
        print("[ZEMALA] Frage lokales Modell an...")
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            antwort = res.get("content", "").strip()
            print(f"\n[ANTWORT]\n{antwort}\n")
    except Exception as e:
        print(f"[FEHLER] Verbindung zu llama.cpp fehlgeschlagen (Läuft der Server auf Port 8080?): {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        ask_system(" ".join(sys.argv[1:]))
    else:
        print("Nutze: python3 zemala_query.py \"Deine Frage an das System\"")
