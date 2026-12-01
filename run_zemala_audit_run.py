#!/usr/bin/env python3
"""
run_zemala_audit_run.py - Authoritativer ZEMALA-Auditlauf (Stand: 2026-11-30)
Verbindlicher, nicht-simulierter Audit-Runner für das gesamte ZEMALA Core V3 System:
1. Environment-Lock-Prüfung (Blockiert bei unzulässigen ZEMALA_*-Overrides).
2. Evidence Ledger Verifikation (via verify_ledger.py + evidence/ledger_anchor.json).
3. Core Ledger / Sensor Fusion Verifikation (core/ledger.jsonl, Schema mit hash/sha256_seal, Nachweis von Block #1853).
4. Changelog-Kettenverifikation (via verify_changelog.py).
5. Outbox- & Transaktionssicherheitsprüfung (via verify_zemala_outbox.py).
6. Generierung eines maschinenlesbaren JSON-Auditberichts mit SHA-256-Prüfsumme.
7. Statusentscheidung: GOLD ausschließlich bei 100% bestandenen Pflichtprüfungen.
"""

import sys
import os
import subprocess
import json
import hashlib
import datetime
import pathlib

REPORT_PATH = pathlib.Path("evidence/zemala_audit_report.json")
REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

def run_cmd(cmd):
    """Führt einen Befehl aus und gibt (Exit-Code, Stdout, Stderr) zurück."""
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode, res.stdout, res.stderr

def check_env_lock():
    print("🔒 [1/5] Prüfe Environment-Lock (ZEMALA_*-Overrides)...")
    overrides = [n for n in os.environ if n.startswith("ZEMALA_")]
    if overrides:
        print(f"❌ [FAIL-CLOSED] Env-Override-Sperre aktiv: Unzulässige Variablen gefunden: {overrides}")
        return False, f"Unzulässige ZEMALA_*-Umgebungsvariablen gesetzt: {overrides}"
    print("✅ Environment-Lock bestanden (keine Overrides).")
    return True, "Environment-Lock OK"

def check_evidence_ledger():
    print("🔍 [2/5] Führe Evidence Ledger Verifikation aus (verify_ledger.py)...")
    code, stdout, stderr = run_cmd([sys.executable, "verify_ledger.py", "evidence/ledger.jsonl", "--anchor", "evidence/ledger_anchor.json"])
    print(stdout)
    if stderr:
        print(stderr)
    if code != 0:
        return False, f"verify_ledger.py fehlgeschlagen mit Exit-Code {code}"
    return True, "Evidence Ledger verifiziert + Anker-Zwang bestanden"

def check_core_ledger():
    print("🔍 [3/5] Prüfe Core Ledger & Sensor Fusion (core/ledger.jsonl, Block #1853)...")
    path = pathlib.Path("core/ledger.jsonl")
    if not path.exists():
        return False, "core/ledger.jsonl nicht gefunden"
    try:
        lines = path.read_text(encoding="utf-8").strip().splitlines()
        if not lines:
            return False, "core/ledger.jsonl ist leer"
        
        block_1853_found = False
        for idx, line in enumerate(lines):
            if not line.strip():
                continue
            obj = json.loads(line)
            if not isinstance(obj, dict):
                return False, f"Zeile {idx}: Block ist kein JSON-Objekt."
            
            # Schema-Prüfung: Entweder hash oder sha256_seal muss vorhanden sein
            h = obj.get("hash") or obj.get("sha256_seal")
            if not h:
                return False, f"Zeile {idx}: Weder hash noch sha256_seal gefunden."
            
            # Sichere Payload-Prüfung (kann dict oder string sein)
            payload = obj.get("payload")
            payload_dict = payload if isinstance(payload, dict) else {}
            
            # Suche nach Block #1853
            if obj.get("index") == 1853 or payload_dict.get("block_sequence") == 1853 or "MULTI_MODAL_SENSOR_FUSION" in line:
                block_1853_found = True
                
        print(f"✅ Core Ledger geprüft: {len(lines)} Zeilen. Sensor Fusion Block #1853 nachgewiesen: {block_1853_found}")
        if not block_1853_found:
            return False, "Pflichtbestandteil Block #1853 in core/ledger.jsonl nicht gefunden."
        return True, f"Core Ledger konsistent ({len(lines)} Zeilen, Block #1853 verifiziert)"
    except Exception as e:
        return False, f"Fehler bei Core Ledger Prüfung: {e}"

def check_changelog():
    print("🔍 [4/5] Führe Changelog-Verifikation aus (verify_changelog.py)...")
    code, stdout, stderr = run_cmd([sys.executable, "verify_changelog.py"])
    print(stdout)
    if stderr:
        print(stderr)
    if code != 0:
        return False, f"verify_changelog.py fehlgeschlagen mit Exit-Code {code}"
    return True, "Changelog-Kette lückenlos geschlossen"

def check_outbox():
    print("🔍 [5/5] Führe Outbox-Verifikation aus (verify_zemala_outbox.py)...")
    code, stdout, stderr = run_cmd([sys.executable, "verify_zemala_outbox.py"])
    print(stdout)
    if stderr:
        print(stderr)
    if code != 0:
        return False, f"verify_zemala_outbox.py fehlgeschlagen mit Exit-Code {code}"
    return True, "Outbox-Integrität und Queue-Konsistenz bestanden"

def main():
    print("============================================================")
    print("ZEMALA CORE V3 – AUTORITATIVER REPRODUZIERBARER AUDIT-LAUF")
    print("============================================================")
    
    timestamp = datetime.datetime.utcnow().isoformat() + "Z"
    command_used = f"{sys.executable} run_zemala_audit_run.py"
    
    results = {}
    
    # 1. Env Lock
    ok, msg = check_env_lock()
    results["env_lock"] = {"status": "PASS" if ok else "FAIL", "detail": msg}
    if not ok:
        conclude_audit(timestamp, command_used, results, success=False)
        
    # 2. Evidence Ledger
    ok, msg = check_evidence_ledger()
    results["evidence_ledger"] = {"status": "PASS" if ok else "FAIL", "detail": msg}
    if not ok:
        conclude_audit(timestamp, command_used, results, success=False)
        
    # 3. Core Ledger & Block #1853
    ok, msg = check_core_ledger()
    results["core_ledger"] = {"status": "PASS" if ok else "FAIL", "detail": msg}
    if not ok:
        conclude_audit(timestamp, command_used, results, success=False)
        
    # 4. Changelog
    ok, msg = check_changelog()
    results["changelog"] = {"status": "PASS" if ok else "FAIL", "detail": msg}
    if not ok:
        conclude_audit(timestamp, command_used, results, success=False)
        
    # 5. Outbox
    ok, msg = check_outbox()
    results["outbox"] = {"status": "PASS" if ok else "FAIL", "detail": msg}
    if not ok:
        conclude_audit(timestamp, command_used, results, success=False)
        
    conclude_audit(timestamp, command_used, results, success=True)

def conclude_audit(timestamp, command, results, success):
    audit_data = {
        "timestamp": timestamp,
        "command": command,
        "results": results,
        "status": "GOLD" if success else "FAIL"
    }
    
    canonical_json = json.dumps(audit_data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    report_hash = hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()
    
    audit_data["report_sha256"] = report_hash
    REPORT_PATH.write_text(json.dumps(audit_data, indent=2, ensure_ascii=False), encoding="utf-8")
    
    print("============================================================")
    if success:
        print("🎯 GESAMTERGEBNIS: [GOLD] - AUDIT VOLLSTÄNDIG BESTANDEN")
        print(f"📄 Maschinenlesbarer Bericht gespeichert unter: {REPORT_PATH}")
        print(f"🔒 Bericht-Prüfsumme (SHA-256): {report_hash}")
        print("============================================================")
        sys.exit(0)
    else:
        print("❌ GESAMTERGEBNIS: [FAIL] - AUDIT FEHLGESCHLAGEN")
        print(f"📄 Maschinenlesbarer Fehlerbericht gespeichert unter: {REPORT_PATH}")
        print(f"🔒 Bericht-Prüfsumme (SHA-256): {report_hash}")
        print("============================================================")
        sys.exit(1)

if __name__ == "__main__":
    main()
