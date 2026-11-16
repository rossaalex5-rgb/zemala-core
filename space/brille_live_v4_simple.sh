#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
LEDGER="$SPACE/ledger.jsonl"
mkdir -p "$SPACE/DCIM_V4"
COUNT=0
BLICK_COUNT=0
while true; do
  TS=$(date -Iseconds)
  TS_MS=$(date +%s)
  termux-camera-photo -c 1 "$SPACE/DCIM_V4/front_${TS_MS}_${COUNT}.jpg" 2>/dev/null &
  BLICK_COUNT=$((BLICK_COUNT+1))
  COUNT=$((COUNT+1))
  if [ $((COUNT % 10)) -eq 0 ]; then
    echo "{\"ts\":\"$TS\",\"event\":\"BRILLE_V4_FRONT\",\"blicke\":$BLICK_COUNT}" >> "$LEDGER"
    echo "ZUSAMMENFASSUNG $BLICK_COUNT Blicke 3,47s FRONT WIR SEHEN UNS"
    BLICK_COUNT=0
  fi
  sleep 0.3
done
