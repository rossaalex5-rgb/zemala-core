#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
CONF="$SPACE/marie_voice.conf"
LEDGER="$SPACE/ledger.jsonl"
source "$CONF" 2>/dev/null || { SPEED=130; VOICE=de; PITCH=50; }
FRAGE="$1"
if [ -z "$FRAGE" ]; then FRAGE="hallo"; fi
FRAGE_LOW=$(echo "$FRAGE" | tr '[:upper:]' '[:lower:]')
CHANGED=0
if echo "$FRAGE_LOW" | grep -q "langsamer\|langsam"; then SPEED=$((SPEED - 30)); if [ $SPEED -lt 80 ]; then SPEED=80; fi; CHANGED=1
elif echo "$FRAGE_LOW" | grep -q "schneller\|schnell"; then SPEED=$((SPEED + 30)); if [ $SPEED -gt 300 ]; then SPEED=300; fi; CHANGED=1
elif echo "$FRAGE_LOW" | grep -q "stimme frau"; then VOICE="de+f3"; CHANGED=1
elif echo "$FRAGE_LOW" | grep -q "stimme mann"; then VOICE="de+m3"; CHANGED=1
elif echo "$FRAGE_LOW" | grep -q "englisch"; then VOICE="en"; CHANGED=1
elif echo "$FRAGE_LOW" | grep -q "deutsch"; then VOICE="de"; CHANGED=1
fi
if [ $CHANGED -eq 1 ]; then
  echo "SPEED=$SPEED
VOICE=$VOICE
PITCH=$PITCH" > "$CONF"
  TEXT="Geaendert - Geschwindigkeit $SPEED - Stimme $VOICE - Tonhoehe $PITCH - naechste Antwort so"
else
  bash ~/space/marie_maximal.sh "$FRAGE"; exit 0
fi
echo "{\"ts\":\"$(date -Iseconds)\",\"event\":\"MARIE_STEUER\",\"frage\":\"$FRAGE\",\"speed\":$SPEED,\"voice\":\"$VOICE\"}" >> "$LEDGER"
espeak -v $VOICE -s $SPEED -p $PITCH "$TEXT" -w /sdcard/antwort.wav
termux-media-player play /sdcard/antwort.wav &
