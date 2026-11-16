import os
import requests

def ask_small_thinker(prompt):
    try:
        url = "http://127.0.0.1:8080/v1/chat/completions"
        data = {"messages": [{"role": "user", "content": prompt}]}
        response = requests.post(url, json=data, timeout=30).json()
        return response['choices'][0]['message']['content']
    except:
        return "FEHLER: Modell nicht erreichbar. Läuft Fenster 1 noch?"

def menu():
    while True:
        os.system('clear')
        print("--- KRISTALL THERMUX INTERFACE ---")
        print("1) SmallThinker fragen (Chat)")
        print("2) Handy vibrieren lassen")
        print("3) Speicher-Check (Die 10 GB finden)")
        print("4) Programm beenden")
        
        wahl = input("\nWähle eine Option (1-4): ")

        if wahl == "1":
            frage = input("\nDeine Frage an das lokale Modell: ")
            print("\nÜberlege... (SmallThinker arbeitet)")
            print("-" * 30)
            print(ask_small_thinker(frage))
            input("\n[Enter zum Zurückkehren]")
            
        elif wahl == "2":
            print("\nVibration wird ausgelöst...")
            os.system("termux-vibrate")
            
        elif wahl == "3":
            print("\nSuche nach großen Dateien...")
            os.system("du -h -d 1 | sort -h")
            input("\n[Enter zum Zurückkehren]")
            
        elif wahl == "4":
            print("Bis bald!")
            break

if __name__ == "__main__":
    menu()

