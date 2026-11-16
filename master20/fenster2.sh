#!/bin/bash
# ========================================
# Fenster 2 (Zemala) – Rückmeldungen
# ========================================

# Parameter definieren
ACTION="Blockade im System X erkennen, Intervention A empfehlen"
FOCUS="Verantwortung"
SCENARIO_NAME="Heilungssimulation"
SERVER="http://127.0.0.1:8000"

# Prüfen, ob Szenario existiert
EXISTS=$(curl -s "$SERVER/scenario/$SCENARIO_NAME")

if [[ "$EXISTS" == *"Scenario not found"* ]]; then
    echo "Szenario '$SCENARIO_NAME' existiert nicht, erstelle es..."
    curl -s -X POST "$SERVER/scenario" \
        -H "Content-Type: application/json" \
        -d "{\"name\":\"$SCENARIO_NAME\"}"
    echo "Szenario '$SCENARIO_NAME' erstellt ✅"
fi

# Maßnahme an Zemala senden
RESPONSE=$(curl -s -X POST "$SERVER/simulate" \
    -H "Content-Type: application/json" \
    -d "{\"action\":\"$ACTION\",\"focus\":\"$FOCUS\",\"scenario_name\":\"$SCENARIO_NAME\"}")

# Rückmeldung sauber ausgeben
echo ""
echo "Fenster 2 (Zemala) Rückmeldung:"
echo "$RESPONSE"
echo ""
echo "Rückmeldung: Maßnahme geprüft, Resonanz simuliert ✅"
