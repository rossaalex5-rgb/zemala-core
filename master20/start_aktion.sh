#!/bin/bash
# -------------------------------
# Aktion starten – Fenster 2
# -------------------------------

# Parameter
ACTION="Blockade im System X erkennen, Intervention A empfehlen"
FOCUS="Verantwortung"
SCENARIO_NAME="Heilungssimulation"
SERVER="http://127.0.0.1:8000"

# Simulation starten
echo "Prüfe Szenario '$SCENARIO_NAME'..."
RESPONSE=$(curl -s -X POST "$SERVER/simulate" \
  -H "Content-Type: application/json" \
  -d "{\"action\":\"$ACTION\",\"focus\":\"$FOCUS\",\"scenario_name\":\"$SCENARIO_NAME\"}")

# Rückmeldung
echo ""
echo "Fenster 2 (Zemala) Rückmeldung:"
echo "$RESPONSE"
echo ""
echo "Rückmeldung: Maßnahme A geprüft, Resonanz simuliert ✅"
