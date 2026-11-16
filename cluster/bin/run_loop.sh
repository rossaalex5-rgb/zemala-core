#!/data/data/com.termux/files/usr/bin/bash
# Endlosschleife: führt Klassifikation alle 60 Sekunden aus
while true; do
  python3 ~/cluster/bin/classify_and_move.py
  sleep 60
done
