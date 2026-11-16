#!/data/data/com.termux/files/usr/bin/bash
SPACE=~/space
LEDGER="$SPACE/ledger.jsonl"
while true; do
  echo "{\"ts\":\"$(date -Iseconds)\",\"event\":\"HERZSCHLAG_SPAR\",\"herzschlag\":\"STABIL 08:14 DIRIGENT 100 - SPAR 3% - schlaeft\",\"rhythmus\":3.47}" >> "$LEDGER"
  sleep 30
done
