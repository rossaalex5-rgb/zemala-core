#!/data/data/com.termux/files/usr/bin/bash
set -e

echo "=== ZEMALA QUEUE HANDOFF ==="

python -m py_compile zemala_queue_consumer.py

echo "Syntaxprüfung: PASS"
echo "Starte Übergabe mit Limit 10..."

python zemala_queue_consumer.py --limit 10

echo
echo "=== STATUSKONTROLLE ==="

python - <<'PY'
import sqlite3
from pathlib import Path

db = Path.home() / ".config/zemala/command_gateway.sqlite3"
con = sqlite3.connect(db)

for table in ("command_queue", "process_handoffs"):
    print(f"\n{table}:")
    for row in con.execute(
        f"SELECT status, COUNT(*) FROM {table} GROUP BY status"
    ):
        print(row)

con.close()
PY

echo
echo "=== HANDOFF ABGESCHLOSSEN ==="
