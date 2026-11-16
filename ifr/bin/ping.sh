#!/data/data/com.termux/files/usr/bin/bash

PING_FILE="$HOME/ifr/state/ping.txt"
TIMESTAMP=$(date +"%Y-%m-%d %H:%M:%S")

echo "[PING] OK | $TIMESTAMP" > "$PING_FILE"

echo "Ping gesendet: $TIMESTAMP"
