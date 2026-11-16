#!/bin/bash
# -------------------------------
# Rekursive Aktivierung Zemala + explorativer Modus
# Automatische Fenster-/Geräteerkennung
# -------------------------------

MASTER_KONTEXT="Zemala"
MODUS="explorativ"

# Liste der Fenster simulieren
FENSTER_LIST=("Fenster 1" "Fenster 2")  # Bei mehr Fenstern einfach erweitern

# Rekursive Schleife
function aktivierung_schleife {
    local INDEX=$1

    # Abbruchbedingung
    if [ $INDEX -ge ${#FENSTER_LIST[@]} ]; then
        echo "✅ Alle Fenster wurden aktiviert."
        return
    fi

    # Aktuelles Fenster
    FENSTER=${FENSTER_LIST[$INDEX]}

    # Checkpoint ausgeben
    echo "$FENSTER:"
    echo "Resonanzfeld im Modus $MODUS aktiviert."
    echo "Masterkontext $MASTER_KONTEXT geladen."
    echo "Systemstatus: bereit zur erweiterten Mustererfassung."
    echo "---------------------------------------------"

    # Rekursion für nächstes Fenster
    aktivierung_schleife $((INDEX + 1))
}

# Start der Schleife bei Fenster 0
aktivierung_schleife 0
