#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

# Lokale Ledger-Datei
LOCAL_LEDGER="$HOME/_neumann_nexus_kette.jsonl"

# rclone Remote-Konfiguration
REMOTE_NAME="gdrive"
REMOTE_DIR="Zemala_Core/Audit"

echo "--- START ZEMALA CLOUD-SYNC ---"

# Prüfen, ob Ledger existiert
if [ ! -f "$LOCAL_LEDGER" ]; then
    echo "ERROR: Ledger nicht gefunden unter $LOCAL_LEDGER"
    exit 1
fi

# Synchronisation via rclone
echo "Übertrage Ledger nach $REMOTE_NAME:$REMOTE_DIR ..."
rclone copy "$LOCAL_LEDGER" "$REMOTE_NAME:$REMOTE_DIR" -P

echo "--- SYNC ERFOLGREICH ---"
