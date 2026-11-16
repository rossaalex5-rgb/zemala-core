#!/data/data/com.termux/files/usr/bin/bash

PORT=${1:-8000}
LOGFILE="$HOME/master20/uvicorn_bg.log"

echo "[*] Prüfe alte uvicorn-Prozesse..."
PIDS=$(ps aux | grep '[u]vicorn' | awk '{print $2}')

if [ -n "$PIDS" ]; then
    echo "[*] Beende alte Prozesse: $PIDS"
    kill -9 $PIDS
else
    echo "[*] Keine alten Prozesse gefunden."
fi

echo "[*] Starte uvicorn Server auf Port $PORT im Hintergrund..."
nohup uvicorn context_server:app --host 0.0.0.0 --port $PORT > "$LOGFILE" 2>&1 &

echo "[*] uvicorn läuft jetzt im Hintergrund."
echo "[*] Logs werden in $LOGFILE geschrieben."
