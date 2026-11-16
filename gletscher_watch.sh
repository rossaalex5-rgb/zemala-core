#!/bin/bash
INIT_LUA="/storage/emulated/0/Android/data/net.minetest.minetest/files/Minetest/mods/hmi_core/init.lua"

# 1. ModError an der Wurzel glätten
if [ -f "$INIT_LUA" ]; then
    sed -i 's/"mein_test:datei_block"/":mein_test:datei_block"/g' "$INIT_LUA"
fi

# 2. Passiver Connection-Check (Keine Bind-Fehlzündungen mehr)
echo "[+] Gletscher-Gitter aktiv. Überwache Port 9090 passiv..."
while true; do
    # Versucht sich zu verbinden. Wenn Exit-Code != 0, läuft dort nichts.
    python3 -c "import socket; s=socket.socket(); s.settimeout(1); s.connect(('127.0.0.1', 9090))" 2>/dev/null
    if [ $? -ne 0 ]; then
        echo "[!] Port 9090 ist offline. Starte zemala_core neu..."
        python3 ~/zemala_core.py --port 9090 > /dev/null 2>&1 &
        sleep 5
    fi
    sleep 3.47
done
