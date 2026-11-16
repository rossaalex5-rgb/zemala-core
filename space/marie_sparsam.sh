#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
LEDGER="$SPACE/ledger.jsonl"
source "$SPACE/marie_voice.conf" 2>/dev/null
if [ -z "$SPEED" ]; then SPEED=130; fi
if [ -z "$VOICE" ]; then VOICE=de; fi
LAST_BAT=0
LAST_NOTIFY=0
while true
do
  BAT=$(termux-battery-status 2>/dev/null | grep -o '"percentage": [0-9]*' | grep -o '[0-9]*')
  if [ -z "$BAT" ]; then BAT="54"; fi
  NOW=$(date +%s)
  DIFF=$((BAT - LAST_BAT))
  if [ ${DIFF#-} -gt 5 ] && [ $((NOW - LAST_NOTIFY)) -gt 300 ]
  then
    TEXT="Batterie $BAT Prozent - vorher $LAST_BAT - $BAT Prozent - System geht vor - du bist nur Impuls - motivierendes"
    espeak -v $VOICE -s $SPEED -p 50 "$TEXT" -w /sdcard/antwort.wav
    termux-media-player play /sdcard/antwort.wav &
    termux-notification --id "marie_sparsam" --title "Marie - $BAT Prozent - sparsam" --content "$TEXT" --priority low 2>/dev/null
    LAST_BAT=$BAT
    LAST_NOTIFY=$NOW
  fi
  TXT=$(termux-speech-to-text 2>/dev/null)
  if [ -n "$TXT" ]
  then
    LOW=$(echo "$TXT" | tr '[:upper:]' '[:lower:]')
    if echo "$LOW" | grep -q "marie.*geh los\|geh los.*system geht vor\|endlich da sein\|system geht vor.*impuls\|mach was zu tun ist\|sehen wie es geht\|batterie\|sprechen.*minetest\|npc"
    then
      if [ $((NOW - LAST_NOTIFY)) -gt 10 ]
      then
        bash $SPACE/marie_event.sh "$TXT"
        LAST_NOTIFY=$NOW
      fi
    fi
  fi
  sleep 3.47
done
