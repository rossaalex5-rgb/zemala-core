#!/bin/bash
SOURCE="/sdcard/Zemala/11_Spitze_Antenne/main.dart"
TARGET="/sdcard/Zemala/11_Spitze_Antenne/zemala_sonde"

echo "[ZEMALA] Schmiede die Sonde..."
if dart compile exe "$SOURCE" -o "$TARGET"; then
    chmod +x "$TARGET"
    echo "[ZEMALA] ERFOLG: Die Sonde ist aktiv."
    echo "[ZEMALA] Starten mit: ./$TARGET"
else
    echo "[ZEMALA] FEHLER: Materie-Widerstand."
fi
