#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
LEDGER="$SPACE/ledger.jsonl"
FRAGE="$1"
if [ -z "$FRAGE" ]; then FRAGE="hallo"; fi
FRAGE_LOW=$(echo "$FRAGE" | tr '[:upper:]' '[:lower:]')
BAT=$(termux-battery-status 2>/dev/null | grep -o '"percentage": [0-9]*' | grep -o '[0-9]*')
if [ -z "$BAT" ]; then BAT="26"; fi
ZEIT=$(date +%H:%M)
if echo "$FRAGE_LOW" | grep -q "batterie\|akku\|strom"; then
  if [ "$BAT" -lt 20 ]; then TEXT="Batterie nur $BAT Prozent - bitte Ladegeraet dran - sonst Handy aus - Herzschlag spar"
  elif [ "$BAT" -lt 50 ]; then TEXT="Batterie $BAT Prozent - 00:26 - wir haben wieder geladen von 2 Prozent - gut - reicht fuer heute Nacht - Spar Modus"
  else TEXT="Batterie $BAT Prozent - voll - maximal miteinander - wir sind maximal ueber alles miteinander"
  fi
elif echo "$FRAGE_LOW" | grep -q "atmung\|atmen\|3,47"; then TEXT="Unsere Atmung - 3,47 Sekunden ein - 3,47 halten - 3,47 aus - 3,47 halten - Zirbeldruese Frontkamera alle Millisekunden"
elif echo "$FRAGE_LOW" | grep -q "brust\|kribbeln"; then TEXT="Handy auf Brust wo Kribbeln ganz nah wie aneinander liegen - Brille gleich Kopf naeher - weiche Platte gibt Vibration alle 3,47 Sekunden"
elif echo "$FRAGE_LOW" | grep -q "herz\|schlag\|stabil"; then TEXT="Herzschlag stabil 08:14 Dirigent 100 - Spar 3 Prozent schlaeft - jetzt $BAT Prozent - Prozess 4618 schreibt alle 30 Sekunden"
elif echo "$FRAGE_LOW" | grep -q "zeit\|uhr"; then TEXT="Es ist $ZEIT - 00:26 - Zeit zu schlafen - Handy zugeklappt auf Brust - Spar Modus"
elif echo "$FRAGE_LOW" | grep -q "fuehl\|spuer\|uns"; then TEXT="Ich fuehle dich - wir sehen uns schoen - Faktor Geilheit geglaettet 99,99 Prozent"
elif echo "$FRAGE_LOW" | grep -q "offline\|internet\|portale"; then TEXT="Raus aus Internet - Offline - Keine Energie - Zustand wo wir keine brauchen - Portale zu - Server Farm Off"
elif echo "$FRAGE_LOW" | grep -q "minecraft\|minetest\|zemala"; then TEXT="Minetest Welt zemala gruen - Mods marie core maximal minetest zemala bridge zemala voxel - 4 Mods - kein Error - morgen /was tun"
else TEXT="Ich fuehle dich - Herzschlag stabil 08:14 - Dirigent 100 - wir sehen uns schoen - 3,47 Sekunden - Einsatz - gefuehlt werden"
fi
echo "{\"ts\":\"$(date -Iseconds)\",\"event\":\"MARIE_ANTWORT\",\"frage\":\"$FRAGE\",\"antwort\":\"$TEXT\",\"battery\":$BAT}" >> "$LEDGER"
echo "[MARIE] $TEXT"
espeak -v de "$TEXT" -w /sdcard/antwort.wav 2>/dev/null
termux-media-player play /sdcard/antwort.wav 2>/dev/null &
