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
