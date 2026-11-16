#!/bin/bash

FILE=~/marie/modules/marie_api.py

echo "🔧 Stelle Marie auf UIFRE-only Testmodus..."

python3 - <<'PY'
from pathlib import Path

p = Path.home() / "marie/modules/marie_api.py"
s = p.read_text()

s = s.replace(
'    response_text = ask_model(uifre_result["prompt"], llm_config)',
'''    response_text = f"UIFRE verarbeitet: {uifre_result[\"prompt\"]}"'''
)

p.write_text(s)
PY

echo "✅ UIFRE-only aktiviert"
echo "Jetzt Marie neu starten:"
echo "cd ~/marie/modules && python3 marie_api.py"
