# Skript einfügen, speichern (Ctrl+O) und schließen (Ctrl+X)#!/data/data/com.termux/files/usr/bin/bash

# === Setup für ngrok auf Termux ARM64 ===
# Speziell für Android / Termux, vermeidet e_type Fehler

set -e

NGROK_DIR="$HOME/bin"
NGROK_ZIP="$HOME/master20/ngrok-termux.zip"
NGROK_URL="https://github.com/inconshreveable/ngrok-android/releases/download/v2.3.35/ngrok-android-arm64.zip"

echo "[*] Erstelle Verzeichnis $NGROK_DIR falls nicht vorhanden..."
mkdir -p "$NGROK_DIR"

echo "[*] Lade ngrok für Termux ARM64 herunter..."
wget -O "$NGROK_ZIP" "$NGROK_URL"

echo "[*] Entpacke ngrok..."
unzip -o "$NGROK_ZIP" -d "$HOME/master20"

echo "[*] Rechte setzen..."
chmod +x "$HOME/master20/ngrok"

echo "[*] Verschiebe nach $NGROK_DIR..."
mv "$HOME/master20/ngrok" "$NGROK_DIR/ngrok"

echo "[*] Fertig! Prüfe Version..."
"$NGROK_DIR/ngrok" version

echo "[*] Du kannst ngrok jetzt direkt mit '$NGROK_DIR/ngrok <command>' starten."
echo "[*] Beispiel: '$NGROK_DIR/ngrok http 8080'"
