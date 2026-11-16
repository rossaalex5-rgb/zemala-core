#!/data/data/com.termux/files/usr/bin/bash

echo "=== IFR BATCH RUNNER START ==="

# 1. Ping
~/ifr/bin/ping.sh

# 2. Resonanz
~/ifr/bin/resonanz.sh

# 3. Export
~/ifr/bin/export.sh

echo "=== IFR BATCH RUNNER ENDE ===
