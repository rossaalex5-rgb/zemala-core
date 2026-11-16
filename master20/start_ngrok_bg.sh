#!/data/data/com.termux/files/usr/bin/bash
# start_ngrok_bg.sh
# Sauberes Starten von ngrok im Hintergrund mit Logging

# Port aus Parameter, default 8080
PORT=${1:-8080}

# Log-Datei
LOGFILE="$HOME/master20/ngrok_bg.log"

# Wakelock aktivieren, Termux bleibt aktiv
termux-wake-lock

echo "[*] Starte ngrok auf Port $PORT im Hintergrund..."
echo "[*] Logs werden in $LOGFILE geschrieben"

# ngrok über termux-chroot starten, im Hintergrund, Ausgaben in Logfile
termux-chroot bash -c "~/bin/ngrok http $PORT > \"$LOGFILE\" 2>&1 &"

echo "[*] ngrok wurde gestartet. Du kannst das Log mit 'tail -f $LOGFILE' verfolgen."
echo "[*] Aktuelles Terminal ist frei."
