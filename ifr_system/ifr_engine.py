import json
import sys
import requests
from datetime import datetime

def init_state():
    try:
        with open("state.json", "r") as f:
            state = json.load(f)
    except:
        state = {}
    
    # Schutz gegen KeyError 'context_memory' (Fix für Bild 1)
    if "context_memory" not in state: state["context_memory"] = []
    if "stability_score" not in state: state["stability_score"] = 0.5
    return state

def call_local_llama(prompt):
    # Verbindung zum Server aus deinem 2. Screenshot
    url = "http://127.0.0.1:8080/completion"
    payload = {
        "prompt": f"\n\n### User: {prompt}\n### Assistant:",
        "n_predict": 128
    }
    try:
        # Kurzer Timeout, damit das System bei Fehlern nicht hängt
        response = requests.post(url, json=payload, timeout=10)
        return response.json()["content"].strip()
    except Exception as e:
        return f"[OFFLINE-STÖRUNG] Llama-Server nicht erreichbar: {e}"

def process_cycle(text, state):
    # Ingest
    state["context_memory"].append({"in": text, "ts": str(datetime.now())})
    if len(state["context_memory"]) > 5: state["context_memory"] = state["context_memory"][-5:]
    
    # Lokales Reasoning (Direkt-Abfrage an deinen Server)
    output = call_local_llama(text)
    
    # Stabilität anpassen
    state["stability_score"] = round(max(0.0, min(1.0, state["stability_score"] + 0.02)), 3)
    
    return output, state

if __name__ == "__main__":
    state = init_state()
    user_input = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Status-Check"
    
    output, state = process_cycle(user_input, state)
    
    with open("state.json", "w") as f:
        json.dump(state, f, indent=2)
        
    print(f"\n--- ZEMALA OFFLINE (SmallThinker) ---\n{output}\n------------------------------------")
