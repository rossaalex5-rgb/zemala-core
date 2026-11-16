#!/bin/bash
# ZEMALA INVENTUR | REINE DURCHLEUCHTUNG
OUT="TERMUX_INVENTUR.md"

echo "# 🔱 TERMUX GESAMT-INVENTUR" > $OUT
echo "Generiert am: $(date)" >> $OUT
echo "---" >> $OUT

echo "## 📂 1. DIE GROSSEN BROCKEN (Speicherfresser)" >> $OUT
echo "\`\`\`" >> $OUT
# Zeigt die 20 größten Verzeichnisse (damit wir sehen, wo die Leichen liegen)
du -h $HOME --max-depth=3 2>/dev/null | sort -hr | head -n 20 >> $OUT
echo "\`\`\`" >> $OUT

echo "## ⚙️ 2. DIE MASCHINERIE (Installierte Binaries)" >> $OUT
echo "\`\`\`" >> $OUT
# Listet alles in deinem bin-Ordner, damit wir wissen, was Marie wirklich kann
ls $PREFIX/bin >> $OUT
echo "\`\`\`" >> $OUT

echo "## 📜 3. SKRIPT-CLUSTER (Logik-Zentren)" >> $OUT
echo "\`\`\`" >> $OUT
# Findet alle .sh und .py Dateien und zeigt, wo sie sich ballen
find $HOME -maxdepth 4 -name "*.sh" -o -name "*.py" | sed "s|$HOME/||" | cut -d/ -f1 | uniq -c >> $OUT
echo "\`\`\`" >> $OUT

echo "## 📡 4. DAS NETZWERK-SKELETT" >> $OUT
echo "\`\`\`" >> $OUT
# Welche Ports sind theoretisch belegbar?
grep -r "port" $HOME --include="*.py" --include="*.sh" 2>/dev/null | head -n 20 >> $OUT
echo "\`\`\`" >> $OUT

termux-vibrate -d 100
echo "DURCHLEUCHTUNG FERTIG. Datei: $OUT"
