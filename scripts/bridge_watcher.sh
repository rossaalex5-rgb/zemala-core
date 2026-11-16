#!/data/data/com.termux/files/usr/bin/bash
# ZEMALA BRIDGE WATCHER V220.0
# Takt: 3,47s | Port: 8080

PORT=8080

while true; do
    # Prüfe rezeptiv, ob der Port 8080 offen ist (Socket-Resonanz)
    if ! python3 -c "import socket; s=socket.socket(); s.settimeout(1); s.connect(('127.0.0.1', $PORT))" 2>/dev/null; then
        echo "[WATCHER] Bridge-Absturz erkannt. Restabilisierung eingeleitet..."
        
        # Starte die Bridge in einer unsterblichen Tmux-Sitzung namens 'z-bridge'
        tmux has-session -t z-bridge 2>/dev/null
        if [ $? != 0 ]; then
            tmux new-session -d -s z-bridge 'node ~/bridge.js'
        else
            tmux kill-session -t z-bridge
            tmux new-session -d -s z-bridge 'node ~/bridge.js'
        fi
        termux-toast -b gold -c black "Zemala Bridge restabilisiert"
        termux-vibrate -d 100
    fi
    # Zemala-Taktung zur Schonung des Snapdragon 888
    sleep 3.47
done
