#!/bin/bash
# ZEMALA TERMUX REAL-MAPPER | STUFE 100
OUT="ZEMALA_CORE_MAP.md"

echo "# 🔱 TERMUX SYSTEM-KARTE: IST-ZUSTAND" > $OUT
echo "Scan-Zeitpunkt: $(date)" >> $OUT
echo "---" >> $OUT

echo "## 📡 I. AKTIVE PROZESSE (Puls)" >> $OUT
echo "\`\`\`" >> $OUT
pgrep -fl "python|bash|node|llama|ngrok" || echo "Keine aktiven Cluster-Prozesse gefunden." >> $OUT
echo "\`\`\`" >> $OUT

echo "## 🔌 NETZWERK & PORTS (Antennen)" >> $OUT
echo "\`\`\`" >> $OUT
ss -tulpn | grep LISTEN || echo "Keine offenen Ports." >> $OUT
echo "\`\`\`" >> $OUT

echo "## 📂 STRUKTUR-ANALYSE (Territorium)" >> $OUT
echo "Die wichtigsten Knotenpunkte im System:" >> $OUT
echo "\`\`\`" >> $OUT
# Scannt die Tiefe deiner Projekte
find $HOME -maxdepth 3 -not -path '*/.*' -type d >> $OUT
echo "\`\`\`" >> $OUT

echo "## 💎 MODELL-INVENTAR (GGUF)" >> $OUT
echo "\`\`\`" >> $OUT
find $HOME -name "*.gguf" -exec ls -lh {} + 2>/dev/null || echo "Keine GGUF-Modelle gefunden." >> $OUT
echo "\`\`\`" >> $OUT

echo "## 🛠️ TOOL-CHECK (Souveränität)" >> $OUT
echo "\`\`\`" >> $OUT
for tool in python rclone ngrok node ipfs curl; do
    printf "%-10s: %s\n" "$tool" "$(command -v $tool || echo 'NICHT INSTALLIERT')" >> $OUT
done
echo "\`\`\`" >> $OUT

termux-vibrate -d 200
echo "Vollzug. Die Karte wurde in $OUT versiegelt."
