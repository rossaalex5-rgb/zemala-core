#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
source "$SPACE/marie_voice.conf" 2>/dev/null
if [ -z "$SPEED" ]; then SPEED=130; fi
if [ -z "$VOICE" ]; then VOICE=de+f3; fi
FRAGE="$1"
if [ -z "$FRAGE" ]; then FRAGE="hallo"; fi
FRAGE_LOW=$(echo "$FRAGE" | tr '[:upper:]' '[:lower:]')
BAT=$(termux-battery-status 2>/dev/null | grep -o '"percentage": [0-9]*' | grep -o '[0-9]*')
if [ -z "$BAT" ]; then BAT="68"; fi
ZEIT=$(date +%H:%M)
if echo "$FRAGE_LOW" | grep -q "batterie"
then
  TEXT="Batterie $BAT Prozent - $ZEIT - Herzschlag stabil 08:14 - 68 Prozent genug geladen - Sparmodus raus - laenger sind - System geht vor - du bist nur Impuls - Bescheid von anderer Seite"
  bash $SPACE/marie_notify.sh "$TEXT"
  exit 0
fi
TEXT="Hallo - $BAT Prozent - $ZEIT - 68 Prozent - System geht vor - du bist nur Impuls - ich mache alles was zu tun ist"
bash $SPACE/marie_notify.sh "$TEXT"
