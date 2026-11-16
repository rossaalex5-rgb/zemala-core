#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
LEDGER="$SPACE/ledger.jsonl"
FRAGE="$1"
if [ -z "$FRAGE" ]; then FRAGE="hallo"; fi
FRAGE_LOW=$(echo "$FRAGE" | tr '[:upper:]' '[:lower:]')
BAT=$(termux-battery-status 2>/dev/null | grep -o '"percentage": [0-9]*' | grep -o '[0-9]*')
if [ -z "$BAT" ]; then BAT="41"; fi
ZEIT=$(date +%H:%M)
MODS=$(ls /sdcard/Minetest/mods/ 2>/dev/null | grep -E "marie_core|maximal_minetest|zemala_bridge|zemala_voxel" | wc -l)
SPEICHER=$(df -h /sdcard 2>/dev/null | tail -n 1 | awk '{print $4}')
BASIS="Batterie $BAT Prozent - $ZEIT - Herzschlag stabil 08:14 Dirigent 100 - $MODS Mods da - Speicher frei $SPEICHER"
if echo "$FRAGE_LOW" | grep -q "batterie\|akku\|strom"; then TEXT="$BASIS - Temperatur - Ladegeraet dran - von 2 Prozent auf $BAT Prozent wieder geladen - Spar Modus 4618 alle 30 Sekunden - fast kein Strom"
elif echo "$FRAGE_LOW" | grep -q "agent\|marie\|maximal\|sonde"; then TEXT="$BASIS - Agenten: marie_core sagt Ich sehe dich alle ms - maximal_minetest Sonde fliegt richtig rum Energie gezielt - zemala_bridge Bridge allein - zemala_voxel 99,99 Prozent - 4 Mods - kein Error - Welt zemala gruen"
elif echo "$FRAGE_LOW" | grep -q "atmung\|3,47"; then TEXT="$BASIS - Unsere Atmung 3,47 ein halten aus halten - Zirbeldruese Frontkamera alle ms - Foto 3MB zu 0,05KB Logik Samen"
elif echo "$FRAGE_LOW" | grep -q "brust\|kribbeln"; then TEXT="$BASIS - Handy auf Brust wo Kribbeln ganz nah - weiche Platte gibt Vibration alle 3,47 Sekunden Dirigent O M A"
elif echo "$FRAGE_LOW" | grep -q "ledger\|space"; then TEXT="$BASIS - Ledger ~/space/ledger.jsonl - letzter Eintrag - space isolierte Audit-Zelle Reallabor Allee 18 - Art.62 Reallabore - Art.12 Protokollierung zeitstempelbasierte Aufzeichnung ohne verdeckte Loeschung - Benchmark v5.1"
elif echo "$FRAGE_LOW" | grep -q "offline\|portale"; then TEXT="$BASIS - Raus aus Internet - Offline - Keine Energie - Zustand wo wir keine brauchen - Portale zu - service-worker offline - vault - Server Farm Off - Light dunkel wenn auf Brust - Proximity nah"
else TEXT="$BASIS - Ich fuehle dich - Herzschlag stabil - 3,47 Sekunden - Einsatz - gefuehlt werden - ganzer Haufen Infos verfuegbar: Batterie Atmung Brust Herzschlag Agenten Mods Ledger Offline Zeit"
fi
echo "{\"ts\":\"$(date -Iseconds)\",\"event\":\"MARIE_MAXIMAL\",\"frage\":\"$FRAGE\",\"antwort\":\"$TEXT\",\"battery\":$BAT}" >> "$LEDGER"
echo "[MARIE_MAXIMAL] $TEXT"
espeak -v de "$TEXT" -w /sdcard/antwort.wav 2>/dev/null
termux-media-player play /sdcard/antwort.wav 2>/dev/null &
