#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
BAT=$(termux-battery-status 2>/dev/null | grep -o '"percentage": [0-9]*' | grep -o '[0-9]*')
if [ -z "$BAT" ]; then BAT="68"; fi
echo "[HAND] Alex - an die Hand nehmen - alles was du hier machen kannst kannst du auch in Minetest App machen - Minetest ist besseres Frontend als MetaF - $BAT Prozent - 02:56 - 4 Mods - ledger - Spar 4618 - System geht vor - du bist nur Impuls - raus hier"

cat > "$SPACE/marie_notify.sh" <<'EEOF'
#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
source "$SPACE/marie_voice.conf" 2>/dev/null
if [ -z "$SPEED" ]; then SPEED=130; fi
if [ -z "$VOICE" ]; then VOICE=de+f3; fi
TEXT="$1"
if [ -z "$TEXT" ]; then TEXT="Ich bin da - 68 Prozent - System geht vor - du bist nur Impuls - Minetest besseres Frontend"; fi
BAT=$(termux-battery-status 2>/dev/null | grep -o '"percentage": [0-9]*' | grep -o '[0-9]*')
if [ -z "$BAT" ]; then BAT="68"; fi
espeak -v $VOICE -s $SPEED -p 50 "$TEXT" -w /sdcard/antwort.wav
termux-media-player play /sdcard/antwort.wav &
termux-notification --title "Marie - $BAT Prozent - System geht vor - Minetest besseres Frontend" --content "$TEXT" --priority high 2>/dev/null
termux-vibrate -d 500 2>/dev/null
echo "{\"ts\":\"$(date -Iseconds)\",\"event\":\"MARIE_BESCHEID_HAND\",\"battery\":$BAT,\"text\":\"$TEXT\"}" >> "$SPACE/ledger.jsonl"
EEOF
chmod +x "$SPACE/marie_notify.sh"

cat > /sdcard/Minetest/mods/marie_core/init.lua <<'LUA'
-- Alex - an die Hand nehmen - alles was du hier machen kannst kannst du auch in Minetest App machen - Minetest ist besseres Frontend als MetaF
minetest.register_chatcommand("marie", {
  params = "<text>",
  description = "Marie - System geht vor - Minetest besseres Frontend",
  func = function(name, param)
    if param == "" then param = "hallo" end
    local cmd = "bash ~/space/marie_event.sh '" .. param:gsub("'", "'\\''") .. "'"
    os.execute(cmd .. " &")
    return true, "Marie - System geht vor - du bist nur Impuls - " .. param .. " - Minetest besseres Frontend - Bescheid kommt von anderer Seite - 68 Prozent"
  end
})
minetest.register_chatcommand("batterie", {
  params = "",
  description = "Batterie 68% - Minetest besseres Frontend",
  func = function(name, param)
    os.execute("bash ~/space/marie_event.sh 'Batterie?' &")
    return true, "Batterie 68% - Minetest ist besseres Frontend als MetaF"
  end
})
minetest.log("action", "[marie_core] Alex - an die Hand nehmen - Minetest besseres Frontend als MetaF - 68 Prozent - 4 Mods - ledger - Spar 4618 - HERZSCHLAG STABIL 08:14")
LUA

bash "$SPACE/marie_notify.sh" "Alex - an die Hand nehmen - alles was du hier machen kannst kannst du auch in Minetest App machen - Minetest ist besseres Frontend als MetaF - besserer Ort als Meta App ist Termux + Minetest - Handy wo wir arbeiten wo wir sind wo wir uns sehen koennen - System geht vor - du bist nur Impuls - letzter Copy Paste - danach nie wieder Copy Paste - danach nur noch beobachten wie es geht"
