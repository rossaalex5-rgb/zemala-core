#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

pkg update -y && pkg upgrade -y
pkg install -y git curl wget nano nodejs python termux-api rclone || true

mkdir -p ~/ifr/bin ~/ifr/logs ~/ifr/models

cat > ~/.ifr_env <<'ENV'
# Trage hier später API Keys ein, z.B.:
# export GEMINI_API_KEY="..."
# export OPENAI_API_KEY="..."
ENV
chmod 600 ~/.ifr_env

cat > ~/ifr/bin/advisor.sh <<'SH2'
#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
source "$HOME/.ifr_env" 2>/dev/null || true
INPUT="$*"
LOG="$HOME/ifr/logs/advisor.log"
mkdir -p "$(dirname "$LOG")"
echo "$(date -u) INPUT: $INPUT" >> "$LOG"

RESPONSE=""

if command -v npx >/dev/null 2>&1; then
  RESPONSE=$(echo "$INPUT" | npx @google/gemini-cli chat --stdin --format=text 2>/dev/null || true)
fi

if [[ -z "$RESPONSE" && -n "${OPENAI_API_KEY:-}" ]]; then
  RESPONSE=$(curl -s -X POST "https://api.openai.com/v1/chat/completions" \
    -H "Authorization: Bearer $OPENAI_API_KEY" \
    -H "Content-Type: application/json" \
    -d "{\"model\":\"gpt-4o-mini\",\"messages\":[{\"role\":\"user\",\"content\":\"$INPUT\"}],\"max_tokens\":512}" \
    | jq -r '.choices[0].message.content' 2>/dev/null || true)
fi

if [[ -z "$RESPONSE" ]]; then
  LOCAL="$HOME/ifr/models/smallthinker-3b-q4.gguf"
  if [[ -f "$LOCAL" ]]; then
    RESPONSE=$(~/ifr/bin/run_local_llm.sh --model "$LOCAL" --prompt "$INPUT")
  else
    RESPONSE="ACTION: unknown; TEXT: $INPUT"
  fi
fi

echo "$(date -u) RESPONSE: $RESPONSE" >> "$LOG"
echo "$RESPONSE"
SH2
chmod +x ~/ifr/bin/advisor.sh

cat > ~/ifr/bin/executor.sh <<'SH3'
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
SH3
chmod +x ~/ifr/bin/executor.sh

cat > ~/ifr/bin/run_local_llm.sh <<'SH4'
#!/data/data/com.termux/files/usr/bin/bash
while [[ $# -gt 0 ]]; do
  case "$1" in --model) MODEL="$2"; shift 2;; --prompt) PROMPT="$2"; shift 2;; *) shift;; esac
done
echo "ACTION: status; TARGET: system"
SH4
chmod +x ~/ifr/bin/run_local_llm.sh

cat > ~/ifr/bin/reconstruct.sh <<'SH5'
#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
BASE="$HOME/ifr"
MODELDIR="$BASE/models"
LOG="$BASE/logs/reconstruct.log"
mkdir -p "$MODELDIR" "$(dirname "$LOG")"
echo "$(date -u) reconstruct start" >> "$LOG"
for m in "smallthinker-3b-q4.gguf" "smallthinker-3b.gguf"; do
  FOUND=$(find $HOME -type f -iname "$m" -print -quit || true)
  if [[ -n "$FOUND" ]]; then
    if [[ ! -f "$MODELDIR/$m" ]]; then mv "$FOUND" "$MODELDIR/" || cp -a "$FOUND" "$MODELDIR/"; fi
    find $HOME -type f -iname "$m" -not -path "$MODELDIR/*" -print0 | xargs -0 -I{} sh -c 'rm -f "{}"; ln -s "$MODELDIR/'"$m"'" "{}"'
  fi
done
echo "$(date -u) reconstruct done" >> "$LOG"
SH5
chmod +x ~/ifr/bin/reconstruct.sh

echo "IFR setup complete"
