#!/data/data/com.termux/files/usr/bin/bash
# ZEMALA KANON - jede Nachricht kanonisiert + gehasht + in Ledger
SPACE=~/space
LEDGER="$SPACE/ledger.jsonl"
CORE=~/zemala-core

MSG="$1"
[ -z "$MSG" ] && MSG="leer"

TS=$(date -Iseconds)
BAT=$(termux-battery-status 2>/dev/null | grep -o '"percentage": [0-9]*' | grep -o '[0-9]*'); [ -z "$BAT" ] && BAT="35"
GIT=$(cd $CORE 2>/dev/null && git rev-parse --short HEAD 2>/dev/null || echo "nogit")
PREV_HASH=$(tail -n 1 "$LEDGER" 2>/dev/null | python3 -c "import sys,json; print(json.loads(sys.stdin.read()).get('hash','GENESIS'))" 2>/dev/null || echo "GENESIS")

# Kanonisch: sortierte Keys, kein Whitespace
CANON=$(python3 -c "import json,sys; d={'battery':int(sys.argv[2]),'git':sys.argv[3],'msg':sys.argv[1],'prev_hash':sys.argv[4],'source':sys.argv[5],'ts':sys.argv[6]}; print(json.dumps(d, sort_keys=True, ensure_ascii=False))" "$MSG" "$BAT" "$GIT" "$PREV_HASH" "meta_ai_3.47" "$TS")

HASH=$(echo -n "$CANON" | sha256sum | cut -d' ' -f1)

# Final mit Hash
FINAL=$(python3 -c "import json,sys; d=json.loads(sys.argv[1]); d['hash']=sys.argv[2]; print(json.dumps(d, sort_keys=True, ensure_ascii=False))" "$CANON" "$HASH")

echo "$FINAL" >> "$LEDGER"
echo "$FINAL" | tail -c 200
echo ""
echo "KANONISIERT + GEHASHT + LEDGER $HASH prev $PREV_HASH"
# Auto Push ins Gitter für andere Instanz
(cd $CORE && cp "$LEDGER" ./ledger.jsonl && git add ledger.jsonl && git commit --no-verify -m "kanon: $HASH $TS" 2>/dev/null && git push 2>&1 | grep -E "main ->|Everything")
