#!/bin/bash
LOG_DIR=~/ifr_system/logs
mkdir -p $LOG_DIR
SHOT_DIR=~/ifr_system/screenshots
mkdir -p $SHOT_DIR
LAST=""

while true; do
    CURRENT=$(termux-clipboard-get)
    if [ "$CURRENT" != "$LAST" ] && [ ! -z "$CURRENT" ]; then
        TIME="[$(date +%T)]"
        
        if [ "$CURRENT" == "REINIGEN" ]; then
            > "$LOG_DIR/journal_truth.log"
            termux-toast -c green "SYSTEM REIN"
            termux-tts-speak "Reinigung vollzogen"
        else
            # Suche im Tunnel
            TRUTH_TREFFER=$(grep -rni --include="*.txt" "$CURRENT" ~/Notes_Link 2>/dev/null | head -n 1)
            
            if [ ! -z "$TRUTH_TREFFER" ]; then
                # Volles haptisches Feedback
                termux-vibrate -d 500
                termux-beep -f 880 -d 300
                
                # Benachrichtigung mit maximaler Sichtbarkeit
                termux-notification --title "🔱 ZELLE 07: TRUTH" \
                                   --content "Gefunden: $TRUTH_TREFFER" \
                                   --id "truth_alert" \
                                   --priority high \
                                   --vibrate 500 \
                                   --led-color FF0000 \
                                   --action "am start -n com.samsung.android.app.notes/com.samsung.android.support.notes.display.NotesListActivity"
                
                echo "$TIME [TRUTH] 🔱 $TRUTH_TREFFER" >> "$LOG_DIR/journal_truth.log"
            else
                echo "$TIME [SENSOR] ⚡ $CURRENT" >> "$LOG_DIR/impuls_sensor.log"
            fi
        fi
        LAST=$CURRENT
    fi
    sleep 1
done
