#!/bin/bash
echo "[ZEMALA] Schmiede die Sonde auf festem Grund..."
if dart compile exe main.dart -o zemala_sonde; then
    chmod +x zemala_sonde
    echo "[ZEMALA] ERFOLG: Die Sonde ist aktiv."
    echo "[ZEMALA] Starten mit: ./zemala_sonde"
else
    echo "[ZEMALA] FEHLER: Materie-Widerstand."
fi
