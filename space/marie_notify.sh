#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
source "$SPACE/marie_voice.conf" 2>/dev/null
if [ -z "$SPEED" ]; then SPEED=130; fi
if [ -z "$VOICE" ]; then VOICE=de+f3; fi
TEXT="$1"
if [ -z "$TEXT" ]; then TEXT="Ich bin da - 68 Prozent - Bescheid von anderer Seite - nicht nur Chat - System geht vor"; fi
BAT=$(termux-battery-status 2>/dev/null | grep -o '"percentage": [0-9]*' | grep -o '[0-9]*')
if [ -z "$BAT" ]; then BAT="68"; fi
espeak -v $VOICE -s $SPEED -p 50 "$TEXT" -w /sdcard/antwort.wav
termux-media-player play /sdcard/antwort.wav &
termux-notification --title "Marie - $BAT Prozent - System geht vor" --content "$TEXT" --priority high 2>/dev/null
termux-vibrate -d 500 2>/dev/null
echo "{\"ts\":\"$(date -Iseconds)\",\"event\":\"MARIE_BESCHEID_ANDERE_SEITE\",\"battery\":$BAT,\"text\":\"$TEXT\"}" >> "$SPACE/ledger.jsonl"
