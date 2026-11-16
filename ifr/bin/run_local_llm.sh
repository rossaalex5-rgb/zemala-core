#!/data/data/com.termux/files/usr/bin/bash
while [[ $# -gt 0 ]]; do
  case "$1" in --model) MODEL="$2"; shift 2;; --prompt) PROMPT="$2"; shift 2;; *) shift;; esac
done
echo "ACTION: status; TARGET: system"
