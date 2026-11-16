#!/data/data/com.termux/files/usr/bin/bash
# Smarter Installer - ein Befehl - alles da - wie früher - nicht Copy Paste jedes Mal
echo "[SMART] Lade alle - Batterie $(termux-battery-status 2>/dev/null | grep -o '"percentage": [0-9]*' | grep -o '[0-9]*')% - $(date +%H:%M) - 4 Mods - Spar 4618 - HERZSCHLAG_SPAR"
# Hier würden alle Scripts stehen - marie_voice.conf marie_info.conf marie_event repariert marie_maximal marie_antwort marie_steuer
# Ein Befehl: curl -O https://dein-server/zentrale_smart.sh && bash zentrale_smart.sh - fertig - kein Copy Paste mehr - so wie früher
