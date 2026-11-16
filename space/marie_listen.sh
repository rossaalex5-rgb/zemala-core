#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
LEDGER="$SPACE/ledger.jsonl"
CONF_VOICE="$SPACE/marie_voice.conf"
source "$CONF_VOICE" 2>/dev/null || { SPEED=130; VOICE=de; PITCH=50; }
espeak -v $VOICE -s $SPEED "Listen Daemon gestartet - Handy zugeklappt - ich hoere dich - sprich Batterie oder Atmung oder Brust oder weniger oder mehr oder Stimme Frau oder langsamer" -w /sdcard/antwort.wav
termux-media-player play /sdcard/antwort.wav &
while true; do
  termux-microphone-record -f /sdcard/listen.wav -l 3 -q 2>/dev/null
  TEXT=$(termux-speech-to-text -f /sdcard/listen.wav 2>/dev/null | tr '[:upper:]' '[:lower:]')
  if [ -z "$TEXT" ]; then sleep 7; continue; fi
  echo "{\"ts\":\"$(date -Iseconds)\",\"event\":\"LISTEN_HEARD\",\"text\":\"$TEXT\"}" >> "$LEDGER"
  bash ~/space/marie_event.sh "$TEXT"
  sleep 5
done
