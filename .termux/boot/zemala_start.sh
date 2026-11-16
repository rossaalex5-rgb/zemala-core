#!/data/data/com.termux/files/usr/bin/bash

# Clean Start
pkill -f websocket_bridge.py || true
pkill -f start_supervisor.sh || true
sleep 2

# Supervisor starten (startet Bridge automatisch)
nohup bash ~/zemala_api/start_supervisor.sh > ~/zemala_api/supervisor.out 2>&1 & disown
