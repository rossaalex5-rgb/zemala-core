#!/data/data/com.termux/files/usr/bin/bash

echo "===================="
echo "  SYSTEM OBSERVE"
echo "===================="

echo ""
~/zemalaapi/health.sh

echo ""
echo "=== METRICS ==="
~/zemalaapi/metrics.sh

echo ""
echo "=== LOG TAIL ==="
~/zemalaapi/tail.sh
