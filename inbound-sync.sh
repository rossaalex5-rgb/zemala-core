#!/bin/bash
# ZEMALA MASTER SYNC V1.5
BASE_DIR="$HOME/storage/shared/Zemala/Zemala_Root"
DRIVE_DIR="$BASE_DIR/drive_commands"
MCSCRIPTS="/sdcard/Android/data/com.mojang.minecraftpe/files/games/com.mojang/development_behavior_packs/ZemalaHMI/scripts"
SECRET=$(cat ~/.zemala/keys/hmac.key)

echo "Zemala aktiv. Warte auf Cloud-Befehle via rclone..."

while true; do
  # rclone holt Befehle vom Drive (Remote Name: gdrive)
  rclone copy gdrive:ZemalaRoot/drive_commands "$DRIVE_DIR" --quiet

  for file in "$DRIVE_DIR"/*.json; do
    [ -e "$file" ] || continue
    
    # Status extrahieren & Modul für Minecraft schreiben
    STATE=$(jq -r '.state // "IDLE"' "$file")
    cat <<EOM > "$MCSCRIPTS/state_module.js"
export const ZEMALASTATE = { state: "$STATE", timestamp: "$(date +%H:%M:%S)" };
EOM
    
    # Aufräumen: Lokal verschieben & im Drive löschen/archivieren
    mv "$file" "$BASE_DIR/archive/"
    rclone move "$file" gdrive:ZemalaRoot/archive/ --quiet
  done
  sleep 5
done
