#!/data/data/com.termux/files/usr/bin/bash

SRC="/storage/emulated/0/SamsungNotes/Export"
INBOX="$HOME/ingress/notes_inbox"

mkdir -p "$SRC"
mkdir -p "$INBOX"

while true; do
    for f in "$SRC"/*; do
        [ -f "$f" ] || continue

        cp "$f" "$INBOX"/
        echo "$(date '+%Y-%m-%d %H:%M:%S') - Intent received: $f" >> "$HOME/ingress/intent.log"
    done

    sleep 2
done
