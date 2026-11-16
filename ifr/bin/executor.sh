#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
LOG="$HOME/ifr/logs/executor.log"
mkdir -p "$(dirname "$LOG")"
read -r LINE
echo "$(date -u) EXEC INPUT: $LINE" >> "$LOG"
ACTION=$(echo "$LINE" | awk -F';' '{print $1}' | sed 's/ACTION: *//g' | xargs)

case "$ACTION" in
  backup)
    TARGET=$(echo "$LINE" | sed -n 's/.*TARGET: \([^;]*\).*/\1/p' | xargs)
    rclone copy "$TARGET" remote:ifr-backup -P >> "$LOG" 2>&1 || { echo "ERROR: backup failed"; exit 1; }
    echo "OK: backup completed"
    ;;
  status)
    { uptime; df -h; } | tee -a "$LOG"
    ;;
  reconstruct)
    "$HOME/ifr/bin/reconstruct.sh" >> "$LOG" 2>&1 || { echo "ERROR: reconstruct failed"; exit 1; }
    echo "OK: reconstruct completed"
    ;;
  *)
    echo "ERROR: Aktion nicht erlaubt oder unbekannt"
    ;;
esac
