#!/bin/bash
# ZEMALA VISUAL SENSOR - TAKT 3,47s (Simulation)

LOCAL_DIR="/sdcard/DCIM/Screenshots/"
REMOTE_TARGET="drive:Zemala_Galerie_Sync" # Passe den Namen deines rclone-remotes an

echo "Zemala Galerie-Watcher gestartet. Drücke STRG+C zum Beenden."

while true; do
    # rclone copy überträgt nur NEUE oder geänderte Dateien
    rclone copy "$LOCAL_DIR" "$REMOTE_TARGET" --quiet
    
    # Der Takt: Wir pausieren kurz, um den Akku zu schonen
    sleep 5
done
