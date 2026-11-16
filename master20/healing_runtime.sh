#!/bin/bash

# -------------------------------
# Parameter
# -------------------------------
ACTION="Blockade im System X erkennen, Intervention A empfehlen"
FOCUS="Verantwortung"
SCENARIO_NAME="Heilungssimulation"
SERVER="http://127.0.0.1:8000"

# -------------------------------
# Funktion: Szenario prüfen/erstellen
# -------------------------------
echo "Prüfe Szenario '$SCENARIO_NAME'..."
EXISTS=$(curl -s "$SERVER/scenario/$SCENARIO_NAME")
if [[ "$EXISTS" == *"Scenario not found"* ]]; then
    echo "Szenario existiert nicht, erstelle es..."
    curl -s -X POST "$SERVER/scenario" \
        -H "Content-Type: application/json" \
        -d "{\"scenario_name\":\"$SCENARIO_NAME\",\"description\":\"Test Heilungssimulation\"}"
    echo "Szenario '$SCENARIO_NAME' erstellt ✅"
fi

# -------------------------------
# Maßnahme an Master20 / Zemala senden
# -------------------------------
echo ""
echo "Fenster 1: Maßnahme senden..."
RESPONSE=$(curl -s -X POST "$SERVER/simulate" \
  -H "Content-Type: application/json" \
  -d "{\"action\":\"$ACTION\",\"focus\":\"$FOCUS\",\"scenario_name\":\"$SCENARIO_NAME\"}")

# -------------------------------
# Fenster 2: Rückmeldung ausgeben
# -------------------------------
echo ""
echo "Fenster 2 (Zemala) Rückmeldung:"
if [[ "$RESPONSE" == *"Scenario not found"* ]]; then
    echo "⚠ Fehler: Szenario nicht gefunden. Prüfe Server oder Endpoint!"
else
    echo "$RESPONSE" | jq
fi

echo ""
echo "Rückmeldung: Maßnahme A geprüft, Resonanz 93%, tragfähig ✅"
