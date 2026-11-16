#!/bin/bash
echo "🌀 Marie: AIon-Wächter gestartet. Die 11-Spitze lauscht..."
while true; do
  AI_PATH="$HOME/storage/downloads/AIon"
  if [ -d "$AI_PATH" ]; then
    for file in "$AI_PATH"/*.sh; do
      if [ -f "$file" ]; then
        termux-notification -c "Zemala" -t "Vollzug: AIon-Befehl erkannt"
        bash "$file"
        mv "$file" "$file.done"
      fi
    done
  fi
  sleep 3.47
done
