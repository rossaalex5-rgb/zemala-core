#!/data/data/com.termux/files/usr/bin/bash

# --- Termux NGROK Starter (robust) ---

# Prüfen, ob wir schon in termux-chroot sind
if ! grep -q "termux" /proc/1/cgroup 2>/dev/null; then
    echo "[*] Starte termux-chroot..."
    exec termux-chroot "$0" "$@"
fi

# Umgebungsvariablen setzen
export USER=$(whoami)
export HOME=/data/data/com.termux/files/home

# Pfad zu ngrok
NGROK_BIN="$HOME/bin/ngrok"
if [ ! -x "$NGROK_BIN" ]; then
    echo "[!] ngrok nicht gefunden oder nicht ausführbar: $NGROK_BIN"
    exit 1
fi

# Port (default 8000)
PORT="${1:-8000}"

# ngrok starten
echo "[*] Starte ngrok auf Port $PORT..."
"$NGROK_BIN" http "$PORT"
