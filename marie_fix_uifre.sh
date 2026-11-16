#!/bin/bash

set -e

FILE="$HOME/marie/modules/uifre_core.py"

echo "🔧 Marie UIFRE Fix wird angewendet..."

if [ ! -f "$FILE" ]; then
    echo "❌ Datei nicht gefunden: $FILE"
    exit 1
fi

python3 - <<'PY'
from pathlib import Path

file = Path.home() / "marie/modules/uifre_core.py"

text = file.read_text()

old = 'confidence = scores[detected] / len(words) if words else 0'
new = 'confidence = scores.get(detected, 0) / len(words) if words else 0'

if old not in text:
    print("⚠️ Stelle nicht gefunden. Vielleicht bereits repariert.")
else:
    text = text.replace(old, new)
    file.write_text(text)
    print("✅ UIFRE Fix angewendet")

PY

echo ""
echo "Fertig."
echo "Jetzt Marie neu starten:"
echo ""
echo "cd ~/marie/modules"
echo "python3 marie_api.py"
