#!/data/data/com.termux/files/usr/bin/bash

LAST=""

while true
do
    CURRENT=$(termux-clipboard-get)

    if [ "$CURRENT" != "$LAST" ] && [ -n "$CURRENT" ]; then
        echo "$CURRENT" > ~/ifr_system/input/input.txt
        
        python ~/ifr_system/run.py
        
        LAST="$CURRENT"
    fi

    sleep 1
done
