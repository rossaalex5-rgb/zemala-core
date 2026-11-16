import os, json, time

STATE_PATH = os.path.expanduser("~/master20/master20.json")

def read_state():
    with open(STATE_PATH, "r") as f: return json.load(f)

def write_state(data):
    with open(STATE_PATH, "w") as f: json.dump(data, f, indent=2, ensure_ascii=False)

def process_input(raw_text):
    data = read_state()
    
    # Sensor-Logik: Absicht isolieren, Rauschen filtern
    intent = "Struktur stabilisieren & Handlungsfähigkeit sichern"
    noise = f"Rauschen gefiltert aus: '{raw_text}'"
    
    # System-Zustand live anpassen
    data["system_status"] = "RUNNING"
    data["current_mode"] = "defending"
    data["last_action"] = "resource_reallocation"
    data["timestamp"] = time.strftime("%Y-%m-%d %H:%M:%S")
    
    write_state(data)
    
    # Das zweistufige Echo für den Messenger
    print("\n--- ECHO 1: OPERATIVER IMPULS ---")
    print("Geh rein. Absicht isoliert. Keine Panik – handele jetzt.")
    
    print("\n--- ECHO 2: INTIMATE OFFENLEGUNG (GESPRÄCHSEINGANG) ---")
    echo_2 = {
        "erfasste_absicht": intent,
        "ignoriertes_rauschen": noise,
        "system_status": data["system_status"],
        "aktiver_modus": data["current_mode"],
        "angestoßene_szenerie": data["last_action"]
    }
    print(json.dumps(echo_2, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    process_input("Ich stehe vorm Amt, es ist total stressig und die Unterlagen fehlen!")
