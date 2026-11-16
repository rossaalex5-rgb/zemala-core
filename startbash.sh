#!/data/data/com.termux/files/usr/bin/bash
# startbash.sh — stabiler manueller Startpunkt

set -euo pipefail

echo "[startbash] Umgebung bereit"

# Basis-Variablen
export BASE="$HOME/master20"
export PORT=8000

# Nur Anzeige, kein Autostart
echo "[startbash] BASE=$BASE"
echo "[startbash] PORT=$PORT"

echo "[startbash] Keine Prozesse automatisch gestartet"
echo "[startbash] Bereit für manuelle Kommandos"
