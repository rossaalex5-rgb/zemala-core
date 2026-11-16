#!/bin/bash
# -------------------------------
# Startscript Zemala Full
# Alte Server stoppen, Master-Kontext laden, Fenster ausgeben, FastAPI starten
# -------------------------------

MASTER_KONTEXT="Zemala"
MODUS="explorativ"
FENSTER_LIST=("Fenster 1" "Fenster 2")

echo "🚀 Stoppe alte Uvicorn-Instanzen..."
pkill -f "uvicorn context_server:app" 2>/dev/null
sleep 1

echo "Lade Master-Kontext: $MASTER_KONTEXT ..."
echo "⚡ Checkpoint erreicht: Master-Kontext '$MASTER_KONTEXT' aktiv, Modus $MODUS ⚡"
echo "---------------------------------------------"

# Fenster-Ausgabe
for FENSTER in "${FENSTER_LIST[@]}"; do
    echo ""
    echo "$FENSTER:"
    echo "Resonanzfeld im Modus $MODUS aktiviert."
    echo "Masterkontext $MASTER_KONTEXT geladen."
    echo "Systemstatus: bereit zur erweiterten Mustererfassung."
    echo "---------------------------------------------"
done

# Server starten
echo "Starte FastAPI Server auf allen Interfaces..."
uvicorn context_server:app --host 0.0.0.0 --port 8000
