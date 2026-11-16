#!/data/data/com.termux/files/usr/bin/bash
# start_ngrok_bg_safe.sh
# Prüft, ob ngrok läuft, startet es falls nicht, schreibt Logs

PORT=${1:-8080}                     # Standardport 8080, kann beim Aufruf überschrieben werden
LOGFILE="$HOME/master20/ngrok_bg.log"

# Prüfen, ob ngrok bereits läuft
if pgrep -x ngrok >/dev/null; then
    echo "[*] ngrok läuft bereits. PID(s): $(pgrep -x ngrok | tr '\n' ' ')"
    echo "[*] Log-Datei: $LOGFILE"
    exit 0
fi

# Logdatei vorbereiten
mkdir -p "$(dirname "$LOGFILE")"
touch "$LOGFILE"

# ngrok im Hintergrund starten
echo "[*] Starte ngrok auf Port $PORT im Hintergrund..."
nohup ~/bin/ngrok http "$PORT" >> "$LOGFILE" 2>&1 &

# PID merken
NGROK_PID=$!
echo "[*] ngrok gestartet mit PID $NGROK_PID"
echo "[*] Logs werden in $LOGFILE geschrieben"
echo "[*] Aktuelles Terminal ist frei."
