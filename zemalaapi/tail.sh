#!/data/data/com.termux/files/usr/bin/bash
tail -n 50 ~/zemalaapi/ws_log.jsonl 2>/dev/null || echo "no logs"
