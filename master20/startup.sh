#!/bin/bash
# Marie Gateway - Autostart Script

MASTER_DIR="$HOME/master20"
SCRIPTS_DIR="$MASTER_DIR/scripts"
LOGS_DIR="$MASTER_DIR/logs"

# Stelle sicher, dass wir im richtigen Verzeichnis sind
cd "$MASTER_DIR"

echo "🚀 Marie Gateway - System hochfahren..."

# Starte Backend (Port 8000)
echo "   → master20_runtime.py (Port 8000)..."
nohup python3 "$SCRIPTS_DIR/master20_runtime.py" > "$LOGS_DIR/runtime.log" 2>&1 &
sleep 2

# Starte WebSocket-Bridge (Port 8001)
echo "   → websocket_bridge.py (Port 8001)..."
nohup python3 "$SCRIPTS_DIR/websocket_bridge.py" > "$LOGS_DIR/websocket.log" 2>&1 &
sleep 2

# Starte Clipboard-Monitor
echo "   → clipboard_watch.sh..."
nohup bash "$SCRIPTS_DIR/clipboard_watch.sh" > "$LOGS_DIR/clipboard.log" 2>&1 &
sleep 1

# Starte Marie Gateway (die zentrale Logik)
echo "   → marie_gateway.py..."
nohup python3 "$SCRIPTS_DIR/marie_gateway.py" > "$LOGS_DIR/marie.log" 2>&1 &

echo "✅ Marie Gateway System läuft."
echo "📊 Logs: tail -f $LOGS_DIR/*.log"
echo "🔌 Ports: 8000 (Runtime), 8001 (WebSocket)"
