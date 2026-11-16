#!/data/data/com.termux/files/usr/bin/bash

echo "=== HEALTH ==="

pgrep -f websocket_bridge.py >/dev/null && echo "bridge: OK" || echo "bridge: DOWN"
pgrep -f start_supervisor.sh >/dev/null && echo "supervisor: OK" || echo "supervisor: DOWN"

echo "--- WS PORT 3471 ---"
(ss -ltn 2>/dev/null | grep 3471 >/dev/null && echo "ws: LISTENING") || echo "ws: DOWN"

echo "--- LOG SIZE ---"
du -h ~/zemalaapi/ws_log.jsonl 2>/dev/null || echo "no log"
