#!/bin/bash

# -------------------------------
# Parameter
# -------------------------------
SERVER="http://127.0.0.1:8000"
SCENARIO_NAME="Heilungssimulation"
FOCUS="Verantwortung"

# Liste der Maßnahmen
declare -a ACTIONS=(
  "Blockade im System X erkennen, Intervention A empfehlen"
  "System Y stabilisieren, Intervention B durchführen"
  "Ressourcen Z priorisieren, Intervention C aktivieren"
)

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
    sleep 1  # kurz warten, bis Server es registriert
fi

# -------------------------------
# Maßnahmen senden und Rückmeldung
# -------------------------------
for ACTION in "${ACTIONS[@]}"; do
    echo ""
    echo "Fenster 1: Maßnahme senden -> $ACTION"
    
    RESPONSE=$(curl -s -X POST "$SERVER/simulate" \
      -H "Content-Type: application/json" \
      -d "{\"action\":\"$ACTION\",\"focus\":\"$FOCUS\",\"scenario_name\":\"$SCENARIO_NAME\"}")
    
    echo ""
    echo "Fenster 2 (Zemala) Rückmeldung:"
    if [[ "$RESPONSE" == *"Scenario not found"* ]]; then
        echo "⚠ Fehler: Szenario nicht gefunden. Prüfe Server oder Endpoint!"
    else
        echo "$RESPONSE" | jq
    fi
    
    echo ""
    echo "Rückmeldung: Maßnahme geprüft, Resonanz simuliert ✅"
    echo "---------------------------------------------"
done
