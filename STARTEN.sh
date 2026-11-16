#!/usr/bin/env bash
set -e
echo "=== [ZEMALA MASTER ORCHESTRATOR - STUFE 100] ==="

mkdir -p evidence
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

# 1. Lokalitäts- & Cloud-Prüfung (Kein Greenwashing bei aktiven API-Keys)
CLOUD_ISOLATED=true
if [ -n "$GEMINI_API_KEY" ] || [ -n "$OPENAI_API_KEY" ] || env | grep -i "API_KEY" >/dev/null; then
    CLOUD_ISOLATED=false
    echo "⚠️ Warnung: Externe API-Keys in der Umgebung erkannt! Cloud-Isolation ist NICHT gegeben."
else
    echo "✅ Keine externen API-Keys gefunden. Lokale Isolation bestätigt."
fi

# 2. Ledger-Integritätsprüfung
python3 verify_ledger.py ledger.jsonl > evidence/verify_run.log 2>&1
VERIFY_STATUS=$?

# 3. Service-Erreichbarkeit (Port 5000 / 8085)
SERVICE_ACTIVE=false
if nc -z localhost 5000 2>/dev/null || nc -z localhost 8085 2>/dev/null; then
    SERVICE_ACTIVE=true
    echo "✅ Pflichtdienst (Core/MCP) erreichbar."
else
    echo "❌ Pflichtdienst (Core/MCP) NICHT erreichbar."
fi

# 4. Fail-Closed Logik: Ein einziger Fehler erzwingt NON-COMPLIANT
if [ $VERIFY_STATUS -ne 0 ] || [ "$SERVICE_ACTIVE" = false ] || [ "$CLOUD_ISOLATED" = false ]; then
    OVERALL_STATUS="NON-COMPLIANT"
    echo "❌ [FAIL-CLOSED] System ist $OVERALL_STATUS! Abbruch."
    
    cat <<EOF_JSON > evidence/ledger_audit.json
{
  "timestamp": "$TIMESTAMP",
  "auditor_status": "$OVERALL_STATUS",
  "checks": {
    "ledger_intact": $( [ $VERIFY_STATUS -eq 0 ] && echo true || echo false ),
    "service_reachable": $SERVICE_ACTIVE,
    "cloud_isolated": $CLOUD_ISOLATED
  },
  "level": "100"
}
EOF_JSON
    exit 1
else
    OVERALL_STATUS="COMPLIANT"
    echo "✅ [COMPLIANT] Alle Integritäts- und Isolationsprüfungen bestanden."
    
    cat <<EOF_JSON > evidence/ledger_audit.json
{
  "timestamp": "$TIMESTAMP",
  "auditor_status": "$OVERALL_STATUS",
  "checks": {
    "ledger_intact": true,
    "service_reachable": true,
    "cloud_isolated": true
  },
  "level": "100"
}
EOF_JSON
fi
echo "=== [ZEMALA] Audit abgeschlossen. ==="
