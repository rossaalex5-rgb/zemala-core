#!/bin/bash
# ZEMALA DURCHLEUCHTUNG | STUFE 100
OUT="TERMUX_INVENTUR.md"

echo "# 🔱 TERMUX-INVENTUR: DAS HANDBUCH" > $OUT
echo "Scan-Zeit: $(date)" >> $OUT
echo "---" >> $OUT

echo "## 1. TERRITORIUM (Ordner-Struktur)" >> $OUT
echo "\`\`\`" >> $OUT
# Zeigt die ersten 3 Ebenen deiner Hauptprojekte
du -h --max-depth=2 $HOME | sort -hr >> $OUT
echo "\`\`\`" >> $OUT

echo "## 2. WAFFENKAMMER (Installierte Tools)" >> $OUT
echo "\`\`\`" >> $OUT
# Checkt, was wirklich im Pfad liegt
for cmd in python node rclone llama-server ngrok ipfs git; do
  which $cmd >> $OUT 2>/dev/null || echo "$cmd: NICHT GEFUNDEN" >> $OUT
done
echo "\`\`\`" >> $OUT

echo "## 3. LOGIK-CLUSTER (Skript-Inventar)" >> $OUT
echo "\`\`\`" >> $OUT
# Findet alle .sh und .py Files im Home, ohne in .git abzudriften
find $HOME -maxdepth 3 \( -name "*.sh" -o -name "*.py" \) -not -path '*/.*' >> $OUT
echo "\`\`\`" >> $OUT

echo "## 4. ALTLASTEN (Große .bin / .gguf Files)" >> $OUT
echo "\`\`\`" >> $OUT
find $HOME -type f \( -name "*.gguf" -o -name "*.bin" \) -size +50M -exec ls -lh {} + 2>/dev/null >> $OUT
echo "\`\`\`" >> $OUT

termux-vibrate -d 100
echo "Vollzug. Schau in die TERMUX_INVENTUR.md"
