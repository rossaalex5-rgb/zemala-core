#!/data/data/com.termux/files/usr/bin/bash

while true; do
  pgrep -f websocket_bridge.py >/dev/null || \
  nohup python3 ~/zemalaapi/websocket_bridge.py > ~/zemalaapi/ws.out 2>&1 &
  sleep 5
done
