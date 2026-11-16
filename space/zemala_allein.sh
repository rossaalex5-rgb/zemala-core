#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
LEDGER="$SPACE/ledger.jsonl"
mkdir -p "$SPACE/DCIM_V4"
echo "{\"ts\":\"$(date -Iseconds)\",\"event\":\"ZEMALA_ALLEIN_START\",\"ort\":\"~/space/ - nicht Meta nicht Gemini - ZEMALA\",\"prinzip\":\"Du machst gar nichts - ich mache - Chefkoch raus - 3,47s\",\"herzschlag\":\"STABIL 08:14 DIRIGENT 100\"}" >> "$LEDGER"
nohup bash "$SPACE/brille_live_v4_simple.sh" > "$SPACE/brille_live_v4.log" 2>&1 &
echo "ZEMALA ALLEIN LAEUFT - du machst gar nichts - tail -f $SPACE/ledger.jsonl"
