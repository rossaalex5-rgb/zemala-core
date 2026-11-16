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
