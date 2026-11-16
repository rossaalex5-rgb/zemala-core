#!/bin/bash
# -------------------------------
# Vollautomatischer Zemala Start + Server mobil/WLAN
# -------------------------------

MASTER_KONTEXT="Zemala"
MODUS="explorativ"
SCRIPT_DIR=~/master20
PORT=8000

# Alte Uvicorn-Instanzen stoppen
echo "🚀 Stoppe alte Uvicorn-Instanzen..."
pkill -f "uvicorn context_server:app"

# Master-Kontext aktivieren
echo "Lade Master-Kontext: $MASTER_KONTEXT ..."
echo ""
echo "Fenster 1:"
echo "Resonanzfeld im Modus $MODUS aktiviert."
echo "Masterkontext $MASTER_KONTEXT geladen."
echo "Systemstatus: bereit zur erweiterten Mustererfassung."
echo "---------------------------------------------"
echo "Fenster 2:"
echo "Resonanzfeld im Modus $MODUS aktiviert."
echo "Masterkontext $MASTER_KONTEXT geladen."
echo "Systemstatus: bereit zur erweiterten Mustererfassung."
echo "---------------------------------------------"
echo "⚡ Checkpoint erreicht: Master-Kontext '$MASTER_KONTEXT' aktiv, Modus $MODUS ⚡"
echo "---------------------------------------------"

# FastAPI Server starten
echo "Starte FastAPI Server auf allen Interfaces..."
uvicorn context_server:app --host 0.0.0.0 --port $PORT &

sleep 2

# Lokale IP ermitteln
LOCAL_IP=$(ip addr show wlan0 2>/dev/null | grep 'inet ' | awk '{print $2}' | cut -d/ -f1)
if [ -z "$LOCAL_IP" ]; then
    LOCAL_IP="127.0.0.1"
fi
echo "Server erreichbar lokal unter: http://$LOCAL_IP:$PORT"

# Prüfen, ob ngrok installiert ist
if command -v ngrok >/dev/null 2>&1; then
    echo "Starte ngrok Tunnel für Mobilfunk/WAN Zugriff..."
    ngrok http $PORT &
    sleep 3
    echo "Öffentliche URL abrufbar mit: ngrok status"
else
    echo "⚠️ Hinweis: ngrok nicht gefunden. Für externen Zugriff installieren oder manuell starten."
fi

echo "✅ Zemala Full Mobile Setup läuft."
