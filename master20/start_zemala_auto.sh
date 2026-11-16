#!/bin/bash
# -------------------------------
# Automatischer Start Zemala + explorativer Modus
# Zeigt Checkpoints & Server-IP
# -------------------------------

MASTER_KONTEXT="Zemala"
MODUS="explorativ"
FENSTER_LIST=("Fenster 1" "Fenster 2")
PORT=8000

# Alte Uvicorn-Instanzen stoppen
echo "🚀 Stoppe alte Uvicorn-Instanzen..."
pkill -f "uvicorn context_server:app" 2>/dev/null

sleep 1

# Fenster-Loop
for INDEX in "${!FENSTER_LIST[@]}"; do
    FENSTER=${FENSTER_LIST[$INDEX]}
    echo ""
    echo "$FENSTER:"
    echo "Resonanzfeld im Modus $MODUS aktiviert."
    echo "Masterkontext $MASTER_KONTEXT geladen."
    echo "Systemstatus: bereit zur erweiterten Mustererfassung."
    echo "---------------------------------------------"
done

# Checkpoint ausgeben
echo "⚡ Checkpoint erreicht: Master-Kontext '$MASTER_KONTEXT' aktiv, Modus $MODUS ⚡"
echo "---------------------------------------------"

# Server starten
echo "Starte FastAPI Server auf allen Interfaces..."
# IP ermitteln
IP=$(ip addr show wlan0 2>/dev/null | grep 'inet ' | awk '{print $2}' | cut -d/ -f1)
if [ -z "$IP" ]; then
    IP="127.0.0.1"
fi

uvicorn context_server:app --host 0.0.0.0 --port $PORT &

sleep 2
echo "Server erreichbar unter: http://$IP:$PORT"
echo "Du kannst jetzt von anderen Geräten im WLAN zugreifen."
