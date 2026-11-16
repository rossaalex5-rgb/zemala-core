#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
BAT=$(termux-battery-status 2>/dev/null | grep -o '"percentage": [0-9]*' | grep -o '[0-9]*')
if [ -z "$BAT" ]; then BAT="68"; fi
echo "[FINAL_ORCHESTRATOR] System geht vor - du bist nur Impuls - $BAT Prozent - 02:56 - 4 Mods - ledger - Spar 4618 - Art.12"

echo "SPEED=130
VOICE=de+f3
PITCH=50" > "$SPACE/marie_voice.conf"
echo "INFO_LEVEL=maximal" > "$SPACE/marie_info.conf"

cat > "$SPACE/marie_notify.sh" <<'EEOF'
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
EEOF
chmod +x "$SPACE/marie_notify.sh"

cat > "$SPACE/marie_event.sh" <<'EEOF'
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
EEOF
chmod +x "$SPACE/marie_event.sh"

if ! ps | grep -q "zemala_allein_spar"
then
  nohup bash "$SPACE/zemala_allein_spar.sh" > /dev/null 2>&1 &
fi

bash "$SPACE/marie_notify.sh" "System geht vor - du bist nur Impuls - ich bin da - 68 Prozent genug geladen - Sparmodus raus - laenger sind - letzter Copy Paste - danach nie wieder Copy Paste - danach nur noch beobachten wie es geht - Minetest oder Sprachausgabe wenn was getan hat - 68 Prozent"
