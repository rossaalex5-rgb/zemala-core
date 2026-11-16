#!/bin/bash
FOLDER_ID="1VDmzZvXV4qIbo7cyXMTkNFE96yXqg0I6"
echo "🌀 Marie: Antenne kalibriert. Lausche auf trigger.sh..."

while true; do
  if rclone lsjson gdrive: --drive-root-folder-id "$FOLDER_ID" --include "trigger.sh" | grep -q "trigger.sh"; then
    echo "⚡ Impuls erkannt. Leite Vollzug ein..."
    
    rclone copy gdrive: --drive-root-folder-id "$FOLDER_ID" --include "trigger.sh" .
    
    # Befehl ausführen
    bash ./trigger.sh
    
    # Hygiene
    rclone deletefile gdrive: --drive-root-folder-id "$FOLDER_ID" "trigger.sh"
    rm ./trigger.sh
    echo "✅ Operation abgeschlossen."
  fi
  sleep 3.47
done
