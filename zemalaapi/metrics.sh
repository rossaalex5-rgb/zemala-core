#!/data/data/com.termux/files/usr/bin/bash

BRIDGE=$(pgrep -f websocket_bridge.py || true)
SUP=$(pgrep -f start_supervisor.sh || true)
LOGSIZE=$(stat -c%s ~/zemalaapi/ws_log.jsonl 2>/dev/null || echo 0)

cat <<JSON
{
  "bridge_running": $([ -n "$BRIDGE" ] && echo true || echo false),
  "supervisor_running": $([ -n "$SUP" ] && echo true || echo false),
  "log_bytes": $LOGSIZE,
  "timestamp": $(date +%s)
}
JSON
