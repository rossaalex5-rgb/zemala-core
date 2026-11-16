#!/bin/bash
clear
echo -e "\033[1;35m====================================================\033[0m"
echo -e "\033[1;35m      ZEMALA HYGIENE: AUTONOMER TUNNEL-VOLLZUG      \033[0m"
echo -e "\033[1;35m====================================================\033[0m"

# PFAD-PRÜFUNG (A/B: Existieren die Verzeichnisse?)
if [ ! -d "$HOME/master20/logs" ]; then
    mkdir -p "$HOME/master20/logs"
fi

echo -e "\033[1;34m[+] Bereinige blockierte Prozesse...\033[0m"
pkill -f cloudflared
pkill -f python
sleep 1

echo -e "\033[1;34m[+] Zünde Runtime frisch an...\033[0m"
if [ -f "$HOME/master20/scripts/master20_runtime.py" ]; then
    nohup python ~/master20/scripts/master20_runtime.py > ~/master20/logs/runtime.log 2>&1 &
else
    echo -e "\033[1;31m[!] FEHLER: master20_runtime.py nicht gefunden!\033[0m"
fi
sleep 1

echo -e "\033[1;34m[+] Starte Cloudflare-Tunnel (HTTP2)...\033[0m"
nohup cloudflared tunnel --protocol http2 --url http://127.0.0.1:8000 > ~/master20/logs/cloudflared_bg.log 2>&1 &

# DYNAMISCHE SCHLEIFE (A/B: Warten, bis URL generiert wurde)
echo -e "\033[1;33m[*] Suche aktive Tunnel-URL (Dynamic Sync)...\033[0m"
MAX_ATTEMPTS=15
ATTEMPT=1
URL=""

while [ $ATTEMPT -le $MAX_ATTEMPTS ]; do
    echo -e "    -> Prüfzyklus $ATTEMPT/$MAX_ATTEMPTS..."
    
    # Extraktion versuchen
    URL=$(strings ~/master20/logs/cloudflared_bg.log | grep -o 'https://.*trycloudflare.com' | tail -n 1)
    
    if [ -n "$URL" ]; then
        break
    fi
    
    # Fehlerprüfung im Log während des Wartens (A/B Verzweigung)
    if grep -q "ERR" ~/master20/logs/cloudflared_bg.log; then
        echo -e "\033[1;33m    [!] Log meldet Verzögerung, bereite Protokoll-Shift vor...\033[0m"
    fi
    
    sleep 2
    ATTEMPT=$((ATTEMPT+1))
done

# FINALE ENTSCHEIDUNGS-MATRIX
if [ -n "$URL" ]; then
    echo -e "\n\033[1;32m====================================================\033[0m"
    echo -e "\033[1;32m[✓] VOLLZUG! Struktur steht im Null-Latenz-Takt:\033[0m"
    echo -e "\033[1;36m$URL/input\033[0m"
    echo -e "\033[1;32m====================================================\033[0m"
    echo -e "\033[1;33mKopiere die blaue URL und setze sie bei Twilio ein.\033[0m\n"
else
    echo -e "\n\033[1;31m[!] Tunnel-Generierung nach Limit abgebrochen.\033[0m"
    echo -e "\033[1;34m[+] Automatische Fallback-Analyse der letzten Logzeilen:\033[0m\n"
    tail -n 8 ~/master20/logs/cloudflared_bg.log
fi
