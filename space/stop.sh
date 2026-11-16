#!/data/data/com.termux/files/usr/bin/bash
pkill -9 -f marie_listen_347.sh
pkill -9 -f offline_plan_vollgas.sh
pkill -9 -f zemala_347_adaptiv.sh
pkill -9 -f llama
pkill -9 -f brille_live
pkill -9 -f minetest
pkill -9 -f a2a_bridge
echo "STOP - alles aus - nur Ledger aktiv - Gletscher aktiv"
tail -n 5 ~/space/ledger.jsonl
