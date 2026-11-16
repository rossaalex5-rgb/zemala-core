chmod +x ~/master20/start_uvicorn_cloudflared.shchmod +x ~/master20/start_uvicorn_cloudflared.shchmod +x ~/master20/start_uvicorn_cloudflared.sh#!/data/data/com.termux/files/usr/bin/bash
# start_uvicorn_cloudflared.sh
# Sicherer Start von Uvicorn + Cloudflare Tunnel in Termux
# Logs, Watchdog, Hintergrundbetrieb

PORT=${1:-8000}  # Standardport 8000, kann als Argument übergeben werden
BASE_DIR="$HOME/master20"
UVICORN_LOG="$BASE_DIR/uvicorn_bg.log"
CF_LOG="$BASE_DIR/cloudflared_bg.log"
CF_URL_FILE="$BASE_DIR/cloudflared_url.txt"

echo "[*] Aktiviere Wake Lock gegen Android-Kill..."
termux-wake-lock

# Funktion: alte Prozesse beenden
cleanup() {
    echo "[*] Prüfe alte uvicorn- und cloudflared-Prozesse..."
    pkill -f "uvicorn context_server:app" 2>/dev/null
    pkill -f "cloudflared tunnel --url http://localhost:$PORT" 2>/dev/null
}

cleanup

# Watchdog: endloser Loop für Uvicorn + cloudflared
while true; do
    echo "[*] Starte uvicorn auf Port $PORT ..."
    uvicorn context_server:app --host 0.0.0.0 --port $PORT > "$UVICORN_LOG" 2>&1 &
    UVICORN_PID=$!
    echo "[*] uvicorn PID: $UVICORN_PID"

    sleep 2  # kurz warten, damit uvicorn startet

    echo "[*] Starte cloudflared Tunnel auf Port $PORT ..."
    nohup ~/bin/cloudflared tunnel --url http://localhost:$PORT > "$CF_LOG" 2>&1 &
    CF_PID=$!
    echo "[*] cloudflared PID: $CF_PID"

    sleep 5  # sicherstellen, dass cloudflared läuft

    # URL aus Log oder API auslesen
    if [ -f "$CF_LOG" ]; then
        CF_URL=$(grep -o 'https://[0-9a-z.-]*trycloudflare.com' "$CF_LOG" | head -n1)
        if [ -n "$CF_URL" ]; then
            echo "$CF_URL" > "$CF_URL_FILE"
            echo "[*] Aktive Cloudflare URL: $CF_URL"
        else
            echo "[*] URL konnte nicht abgerufen werden. Überprüfe Logs: $CF_LOG"
        fi
    fi

    echo "[*] Alles läuft im Hintergrund (Logs: uvicorn -> $UVICORN_LOG, cloudflared -> $CF_LOG)"
    echo "[*] Warte auf Beendigung von uvicorn..."
    wait $UVICORN_PID

    echo "[*] uvicorn beendet oder wurde gekillt. Neustart in 5 Sekunden..."
    sleep 5
done
