#!/bin/bash
# ZEMALA AIon-Drive-Sog | Takt: 3,47s
# Ordner-ID: 1VDmzZvXV4qIbo7cyXMTkNFE96yXqg0I6
mkdir -p ~/storage/downloads/AIon
echo "🌀 Marie: Antenne auf AIon-Ordner ausgerichtet. Ich lausche..."

while true; do
  # Marie schaut direkt in den Folder via ID
  FILES=$(rclone lsf gdrive: --drive-root-folder-id 1VDmzZvXV4qIbo7cyXMTkNFE96yXqg0I6 --include "*.sh" 2>/dev/null)
  
  if [ ! -z "$FILES" ]; then
    for file in $FILES; do
      termux-notification -c "Zemala" -t "AIon-Impuls empfangen: $file"
      rclone copy gdrive: --drive-root-folder-id 1VDmzZvXV4qIbo7cyXMTkNFE96yXqg0I6 --include "$file" ~/storage/downloads/AIon/
      bash ~/storage/downloads/AIon/"$file"
      rm ~/storage/downloads/AIon/"$file"
      rclone deletefile gdrive: --drive-root-folder-id 1VDmzZvXV4qIbo7cyXMTkNFE96yXqg0I6 "$file"
    done
  fi
  sleep 3.47
done
