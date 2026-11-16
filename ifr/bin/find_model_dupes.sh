#!/data/data/com.termux/files/usr/bin/bash
# Find large model-like files and compute md5 checksums for duplicates
OUT="$HOME/ifr/logs/model_dupes_report.txt"
mkdir -p "$(dirname "$OUT")"
echo "Report generated at $(date -u)" > "$OUT"
find $HOME -type f \( -iname "*.gguf" -o -iname "*.bin" -o -iname "*.pt" -o -size +50M \) -print0 \
  | xargs -0 -I{} sh -c 'md5sum "{}" | awk "{print \$1\"  \"\$2\"  \"$(stat -c%s "{}")}"' >> "$OUT"
echo "Done. See $OUT"
