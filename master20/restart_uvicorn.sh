#!/data/data/com.termux/files/usr/bin/bash
# restart_uvicorn.sh
# Beendet alte uvicorn-Prozesse und startet den Server neu

PORT=8000
APP="context_server:app"

echo "[*] Prüfe alte uvicorn-Prozesse..."
PIDS=$(ps aux | grep uvicorn | grep "$APP" | grep -v grep | awk '{print $2}')

if [ -n "$PIDS" ]; then
    echo "[*] Beende alte Prozesse: $PIDS"
    kill $PIDS
    sleep 1
fi

# Sicherstellen, dass der Port jetzt frei ist
if lsof -i :$PORT > /dev/null; then
    echo "[!] Port $PORT ist noch belegt. Versuch kill -9..."
    kill -9 $(lsof -t -i :$PORT)
    sleep 1
fi

echo "[*] Starte uvicorn Server auf Port $PORT..."
uvicorn $APP --host 0.0.0.0 --port $PORT
