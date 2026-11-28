# ZEMALA Acceptance & Demo Documentation

## Paket 2: API- & Sicherheitsarchitektur-Dokumentation

### 1. Endpunkt-Spezifikation (`/observe`)
- **Methode:** `POST`
- **Authentifizierung:** Bearer Token via `Authorization`-Header (Validierung über `@require_api_token` gegen `ZEMALA_API_TOKEN`).
- **Sicherheitsvorgaben:**
  - Maximale Request-Größe: `64 KB` (`MAX_CONTENT_LENGTH`).
  - Inhaltstyp: `application/json`.
- **Payload-Schema (Required Fields):**
  ```json
  {
    "event_type": "string (non-empty)",
    "timestamp": "string (non-empty)",
    "source": "string (non-empty)",
    "payload": "object (dict)"
  }
  ```
  *(Zusätzliche optionale Felder wie `type`, `user`, `text` und `chat_bridge_turn` werden über eine Teilmengenprüfung (`issubset`) unterstützt).*

### 2. Kryptografische Ledger-Kette (`write_observation`)
- Jedes Observation-Event wird mit einem SHA-256 Hash verkettet (`prev_hash` + `file_hash`).
- Speicherung erfolgt fälschungssicher in `observations.jsonl`.

---

## Paket 3: Demo-Anleitung & Runbook (Runbook & Demo Guide)

### 1. Voraussetzungen & Umgebung vorbereiten
Stellen Sie sicher, dass die `.env`-Datei im Stammverzeichnis existiert und den API-Token enthält:
```env
ZEMALA_API_TOKEN=your-secure-api-token
DISCORD_WEBHOOK_URL=https://...
```

### 2. Testlauf ausführen (Unit- & Integrationstests)
Führen Sie die Integrationstests aus, um die Korrektheit des Validators und Auth-Handlers zu verifizieren:
```bash
pytest test_bridge_observe_integration.py test_bridge_auth.py
```
*(Erwartetes Ergebnis: `6 passed`).*

### 3. Live-Dienste starten
Starten Sie das System über das abgesicherte Startskript:
```bash
./start_zemala.sh
```
Das Skript prüft das `.env`-Environment, bereinigt alte Instanzen und startet:
- **Auto-Cockpit** auf `http://localhost:5000/cockpit`
- **A2A-Server** auf `http://localhost:8080/status` (mit 6.290+ verifizierten Blöcken)

### 4. Live-Funktionalität prüfen
- **A2A-Status abfragen:**
  ```bash
  curl -s http://localhost:8080/status
  ```
- **Cockpit im Browser aufrufen:**
  Öffnen Sie `http://localhost:5000/cockpit`, um den Live-Status und das Sigil einzusehen.
