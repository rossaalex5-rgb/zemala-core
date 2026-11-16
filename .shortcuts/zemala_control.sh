#!/data/data/com.termux/files/usr/bin/bash
cd /data/data/com.termux/files/home
echo "=== ZEMALA Quick Status & Sync ==="
python3 zemala_voice_control.py status
python3 zemala_minetest_sync.py
echo ""
echo "Drücke Enter zum Schließen..."
read
