#!/bin/bash
LAST_CLIP=""

echo "--- ZEMALA CLIPBOARD-RADAR AKTIV ---"
echo "Ich lausche auf deine Kopier-Impulse..."

while true; do
    # Liest die aktuelle Zwischenablage über Termux:API
    CURRENT_CLIP=$(termux-clipboard-get)
    
    # Wenn der Inhalt neu ist, nicht leer und kein System-Feedback
    if [ "$CURRENT_CLIP" != "$LAST_CLIP" ] && [ ! -z "$CURRENT_CLIP" ] && [[ "$CURRENT_CLIP" != ZEMALA* ]]; then
        echo "[!] Neuer Impuls erkannt: $CURRENT_CLIP"
        echo "$CURRENT_CLIP" > ~/ifr_system/input/input.txt
        
        # Startet die Engine
        python ~/ifr_system/run.py
        
        # Aktualisiere LAST_CLIP mit dem, was jetzt im Clipboard liegt 
        # (das ist jetzt die Antwort der KI)
        LAST_CLIP=$(termux-clipboard-get)
    fi
    sleep 2
done
