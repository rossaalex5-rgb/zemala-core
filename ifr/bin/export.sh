#!/data/data/com.termux/files/usr/bin/bash

OUT="$HOME/ifr/state/export.txt"
PING="$HOME/ifr/state/ping.txt"
RES="$HOME/ifr/state/resonanz.txt"

echo "=== SIGNAL EXPORT ===" > "$OUT"
echo "" >> "$OUT"

echo "[PING]" >> "$OUT"
cat "$PING" >> "$OUT"
echo "" >> "$OUT"

echo "[RESONANZ]" >> "$OUT"
cat "$RES" >> "$OUT"
echo "" >> "$OUT"

echo "Export abgeschlossen."
