import os
import json

LEDGER_FILE = "zemala_value_ledger.jsonl"

def show_balance():
    print("\n" + "=" * 50)
    print(" ZEMALA // GESAMTBILANZ & STATUS")
    print("=" * 50)
    try:
        total_units = 0
        total_eur = 0
        count = 0
        with open(LEDGER_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    data = json.loads(line.strip())
                    total_units += data.get('units', 0)
                    total_eur += data.get('eur', 0)
                    count += 1
        print(f" Anzahl Transaktionen: {count}")
        print(f" Gesamtes Kapital:     {total_eur:,.2f} €")
        print(f" Gesamte Units:        {total_units:,.1f} Einheiten")
    except FileNotFoundError:
        print("[INFO] Noch kein Ledger-Eintrag vorhanden.")
    print("=" * 50)

def zemala_menu():
    while True:
        print("\n" + "=" * 50)
        print(" ZEMALA // MASTER-COCKPIT FÜR INVESTOR-RELATIONS")
        print("=" * 50)
        print(" [1] Neuen Tausch erfassen (Fiat zu Units)")
        print(" [2] Investor-Zertifikat erstellen (HTML)")
        print(" [3] Gesamtbilanz & Status anzeigen")
        print(" [4] System verlassen")
        print("=" * 50)
        
        choice = input("Wähle eine Option (1-4): ").strip()
        
        if choice == "1":
            print("\n--- Tausch-Prozess wird gestartet ---")
            os.system("python zemala_exchange.py")
            input("\nDrücke Enter, um zum Menü zurückzukehren...")
        elif choice == "2":
            print("\n--- Zertifikats-Generator wird gestartet ---")
            os.system("python zemala_doc.py")
            input("\nDrücke Enter, um zum Menü zurückzukehren...")
        elif choice == "3":
            show_balance()
            input("\nDrücke Enter, um zum Menü zurückzukehren...")
        elif choice == "4":
            print("\nSitzung beendet. Autonomes Feld stabil. O-M-A. 🕉️")
            break
        else:
            print("\n[FEHLER] Bitte wähle 1 bis 4.")

if __name__ == "__main__":
    zemala_menu()
