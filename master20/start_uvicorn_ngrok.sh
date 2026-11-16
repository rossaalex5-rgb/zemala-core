#!/data/data/com.termux/files/usr/bin/bash

# Ports
UVICORN_PORT=${1:-8000}

# Log-Dateien
UVICORN_LOG="$HOME/master20/uvicorn_bg.log"
NGROK_LOG="$HOME/master20/ngrok_bg.log"
NGROK_URL_FILE="$HOME/master20/ngrok_url.txt"

echo "[*] Prüfe alte uvicorn-Prozesse..."
OLD_UVICORN_PIDS=$(pgrep -f "uvicorn.*context_server:app")
if [ -n "$OLD_UVICORN_PIDS" ]; then
    echo "[*] Beende alte Prozesse: $OLD_UVICORN_PIDS"
    kill -9 $OLD_UVICORN_PIDS 2>/dev/null
fi

# uvicorn im Hintergrund starten
echo "[*] Starte uvicorn Server auf Port $UVICORN_PORT..."
nohup uvicorn context_server:app --host 0.0.0.0 --port $UVICORN_PORT > "$UVICORN_LOG" 2>&1 &
sleep 2

# ngrok starten (über deine eigene ARM64-Binary)
NGROK_BIN="$HOME/bin/ngrok"
if [ ! -f "$NGROK_BIN" ]; then
    echo "[!] ngrok-Binary nicht gefunden in $NGROK_BIN"
else
    echo "[*] Starte ngrok auf Port $UVICORN_PORT..."
    nohup $NGROK_BIN http $UVICORN_PORT > "$NGROK_LOG" 2>&1 &
    sleep 5
    # Versuche URL aus Log zu extrahieren
    if [ -f "$NGROK_LOG" ]; then
        URL=$(grep -o 'https://[a-z0-9]*\.ngrok.io' "$NGROK_LOG" | head -n 1)
        echo "$URL" > "$NGROK_URL_FILE"
        echo "[*] ngrok URL: $URL (gespeichert in $NGROK_URL_FILE)"
    fi
fi

echo "[*] uvicorn läuft auf Port $UVICORN_PORT (Logs: $UVICORN_LOG)"
echo "[*] ngrok läuft auf Port $UVICORN_PORT (Logs: $NGROK_LOG)"
echo "[*] Terminal ist frei, alles läuft im Hintergrund."
