# ZEMALA Core V3 – Reproducibility & Technical Audit Runbook

**Purpose:** This document provides exact, automated, and standalone technical instructions for Yannik's AI auditor and funding reviewers to independently reproduce, execute, and verify the cryptographic integrity, security barriers, and test suites of ZEMALA Core V3.

---

## 🚀 Quick-Start: Fully Automated Audit Run

To execute the authoritative, non-simulated audit runner and generate the cryptographic JSON proof report:

```bash
# Ensure no conflicting environment overrides are active in production mode
env -u ZEMALA_API_TOKEN python3 run_zemala_audit_run.py
```

**Expected Result (`GOLD` Status):**
- Exit Code: `0`
- Generates: `evidence/zemala_audit_report.json` containing individual check statuses (`PASS`), timestamp, command, and SHA-256 report checksum.

---

## 🔍 Step-by-Step Manual Verification Suite

External auditors or automated AI evaluation scripts can execute each verification component individually:

### 1. Cryptographic Ledger Chain & Anchor Verification
Verifies the 12 immutable evidence blocks against the external tamper-evident anchor (`evidence/ledger_anchor.json`).
```bash
env -u ZEMALA_API_TOKEN python3 verify_ledger.py evidence/ledger_anchor.json evidence/ledger.jsonl
```
*Expected Output:* `✅ VERIFICATION PASSED. Alle 12 Bloecke kryptografisch verifiziert + Anker-Zwang bestanden.`

### 2. Changelog Chain Integrity
Verifies the lückenlose (gapless) cryptographic hash chain of system events.
```bash
env -u ZEMALA_API_TOKEN python3 verify_changelog.py
```
*Expected Output:* `✅ CHANGELOG-KETTE GESCHLOSSEN: 10 Einträge (0..9)`

### 3. Outbox & Transaction Queue Consistency
Validates SQLite database integrity, queue state, and process handoffs.
```bash
env -u ZEMALA_API_TOKEN python3 verify_zemala_outbox.py
```
*Expected Output:* `FINAL: PASS`

### 4. API Security & Bridge Unit/Integration Tests
Executes the test suite covering authentication, bearer token validation, and observe endpoint integration.
```bash
pytest test_bridge_auth.py test_bridge_observe_integration.py
```
*Expected Output:* `6 passed`

---

## 🔐 Security & Fail-Closed Invariants

1. **Environment Lock (Prod-Default):**
   - The system enforces a strict fail-closed policy: any unauthorized `ZEMALA_*` environment variable override in production audit mode immediately triggers an exit code `1` and aborts verification.
2. **Cryptographic Sealing:**
   - Every observation and telemetry stream is chained using SHA-256 (`prev_hash` + `hash`), ensuring tail-truncation, insertion, or deletion is mathematically detectable.
3. **Machine-Readable Audit Artifact:**
   - The generated audit report (`evidence/zemala_audit_report.json`) includes a SHA-256 content checksum (`report_sha256`) to prevent tampering with the audit results themselves.
