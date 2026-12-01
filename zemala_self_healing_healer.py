#!/usr/bin/env python3
"""
ZEMALA Self-Healing Loop
Fail-closed remediation with explicit execution verification.
"""

import json
import pathlib
import datetime
import subprocess

DIAGNOSIS_LOG = pathlib.Path("logs/zemala_self_healing_diagnosis.jsonl")
REMEDIATION_LOG = pathlib.Path("logs/zemala_self_healing_remediation.jsonl")

REMEDIATION_LOG.parent.mkdir(parents=True, exist_ok=True)


def execute_remediation(
    *,
    allow_execution=False,
    restart_verifier=None,
    ledger_verifier=None
):
    print("🛠️ [HEALER] Processing prescriptions (fail-closed)...")

    if not DIAGNOSIS_LOG.exists():
        print("[INFO] No diagnosis records found.")
        return []

    lines = DIAGNOSIS_LOG.read_text(encoding="utf-8").splitlines()
    actions_taken = []

    for line in lines:
        if not line.strip():
            continue

        try:
            record = json.loads(line)
            action = record.get("action")
            prescription = record.get("prescription", "")

            status = "NOT_EXECUTED"
            details = "No verified remediation implementation available."

            if "start_zemala.sh" in prescription:
                if not allow_execution:
                    status = "SIMULATED"
                    details = "Restart not executed: execution disabled."
                else:
                    try:
                        result = subprocess.run(
                            ["./start_zemala.sh"],
                            capture_output=True,
                            text=True,
                            check=False
                        )

                        if result.returncode != 0:
                            status = "FAILED"
                            details = result.stderr or "Restart command failed."

                        elif restart_verifier is None:
                            status = "VERIFICATION_FAILED"
                            details = (
                                "Command returned zero, but no service "
                                "health verifier is configured."
                            )

                        elif restart_verifier(record):
                            status = "SUCCESS"
                            details = "Restart executed and independently verified."

                        else:
                            status = "VERIFICATION_FAILED"
                            details = "Restart postcondition not verified."

                    except Exception as exc:
                        status = "FAILED"
                        details = str(exc)

            elif "ledger" in prescription.lower() or "anchor" in prescription.lower():
                if ledger_verifier is None:
                    status = "NOT_EXECUTED"
                    details = (
                        "No cryptographic ledger verifier configured. "
                        "Ledger integrity is NOT established."
                    )
                else:
                    try:
                        if ledger_verifier(record):
                            status = "SUCCESS"
                            details = "Ledger verification completed successfully."
                        else:
                            status = "VERIFICATION_FAILED"
                            details = "Ledger verification rejected the anchor."
                    except Exception as exc:
                        status = "FAILED"
                        details = f"Ledger verification error: {exc}"

            else:
                status = "NOT_EXECUTED"
                details = "Custom prescription has no verified execution handler."

            rem_record = {
                "timestamp": datetime.datetime.now(
                    datetime.timezone.utc
                ).isoformat(),
                "action": action,
                "status": status,
                "details": details
            }

            actions_taken.append(rem_record)

        except Exception as exc:
            actions_taken.append({
                "timestamp": datetime.datetime.now(
                    datetime.timezone.utc
                ).isoformat(),
                "action": "UNKNOWN",
                "status": "FAILED",
                "details": f"Record processing error: {exc}"
            })

    with REMEDIATION_LOG.open("a", encoding="utf-8") as f:
        for item in actions_taken:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
            print(
                f"[REMEDIATION RESULT] "
                f"{item['action']} -> {item['status']}"
            )

    print("[HEALER] Processing cycle completed.")
    return actions_taken


if __name__ == "__main__":
    execute_remediation()
