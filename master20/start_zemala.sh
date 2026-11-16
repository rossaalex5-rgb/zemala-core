
#!/bin/bash
# ---------------------------------------------
# Start-Skript Zemala inkl. Fenster & Server
# ---------------------------------------------

MASTER_KONTEXT="Zemala"
MODUS="explorativ"
FENSTER_LIST=("Fenster 1" "Fenster 2")

echo "Lade Master-Kontext: $MASTER_KONTEXT ..."
sleep 1

# Checkpoint ausgeben
for FENSTER in "${FENSTER_LIST[@]}"; do
    echo ""
    echo "$FENSTER:"
    echo "Resonanzfeld im Modus $MODUS aktiviert."
    echo "Masterkontext $MASTER_KONTEXT geladen."
    echo "Systemstatus: bereit zur erweiterten Mustererfassung."
    echo "---------------------------------------------"
done

# FastAPI Server starten
echo "Starte FastAPI Server auf allen Interfaces..."
# Vorher ggf. alte Instanz beenden
pkill -f "uvicorn context_server:app" 2>/dev/null

# Server starten
uvicorn context_server:app --host 0.0.0.0 --port 8000 &

# Warte kurz, damit der Server hochkommt
sleep 2

# Lokale IP ermitteln (nur WLAN)
IP=$(ip addr show wlan0 2>/dev/null | grep 'inet ' | awk '{print $2}' | cut -d/ -f1)
if [ -z "$IP" ]; then
    IP="127.0.0.1"
fi

echo "Server erreichbar unter: http://$IP:8000"
echo "Du kannst jetzt von anderen Geräten im WLAN zugreifen."
