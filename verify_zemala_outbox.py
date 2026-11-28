import sqlite3
import json
from pathlib import Path
from collections import Counter

DB = Path.home() / ".config/zemala/command_gateway.sqlite3"

def check(condition, message):
    print(("PASS" if condition else "FAIL") + ": " + message)
    return condition

if not DB.is_file():
    raise SystemExit("FAIL: Datenbank nicht gefunden")

con = sqlite3.connect(
    DB.resolve().as_uri() + "?mode=ro",
    uri=True
)

con.row_factory = sqlite3.Row
errors = []

try:
    # Database integrity
    integrity = con.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    check(integrity == "ok", "SQLite integrity_check")

    # Read both tables
    commands = con.execute("""
        SELECT id, action, payload, status
        FROM command_queue
    """).fetchall()

    handoffs = con.execute("""
        SELECT id, command_id, event_type,
               instance_type, process_space,
               handling_mode, operations,
               constraints_json, payload, status
        FROM process_handoffs
    """).fetchall()

    command_map = {r["id"]: r for r in commands}
    handoff_map = {r["command_id"]: r for r in handoffs}

    # Duplicate command references
    duplicates = [
        cid for cid, count in
        Counter(r["command_id"] for r in handoffs).items()
        if count > 1
    ]

    check(not duplicates, "Keine mehrfachen Command-Übergaben")

    # Every pending handoff must have a matching command
    orphaned = [
        h["command_id"] for h in handoffs
        if h["command_id"] not in command_map
    ]

    check(not orphaned, "Keine verwaisten Handoffs")

    # Every HANDOFF_PENDING command must have a handoff
    missing = [
        c["id"] for c in commands
        if c["status"] == "HANDOFF_PENDING"
        and c["id"] not in handoff_map
    ]

    check(not missing, "Keine fehlenden Handoffs")

    # Verify each relationship
    metadata_ok = True
    payload_ok = True
    status_ok = True

    for h in handoffs:
        c = command_map.get(h["command_id"])

        if c is None:
            continue

        if c["status"] != "HANDOFF_PENDING":
            status_ok = False

        if c["payload"] != h["payload"]:
            payload_ok = False

        try:
            data = json.loads(h["payload"])
            operations = json.loads(h["operations"])
            constraints = json.loads(h["constraints_json"])

            valid = (
                data.get("action") == c["action"]
                and h["event_type"] == "PROCESS_INSTANCE_HANDOFF"
                and h["instance_type"] == "LOCAL_PROCESS_SPACE"
                and h["process_space"] == "ZEMALA"
                and h["handling_mode"] == "REPRESENTATIVE_PROCESSING"
                and operations == ["READ", "RECONSTRUCT", "EVALUATE", "RETURN"]
                and "NO_SHELL_EXECUTION" in constraints
                and h["status"] == "PENDING"
            )

            if not valid:
                metadata_ok = False

        except (ValueError, TypeError):
            metadata_ok = False

    check(payload_ok, "Payload-Integrität")
    check(status_ok, "Queue- und Handoff-Status konsistent")
    check(metadata_ok, "Prozessraum-Metadaten und Sicherheitsgrenzen")

    # Summary
    print("\n=== OUTBOX INVENTORY ===")
    print("Commands:", len(commands))
    print("Handoffs:", len(handoffs))

    print("\nCommand statuses:")
    for row in con.execute("""
        SELECT status, COUNT(*) AS amount
        FROM command_queue
        GROUP BY status
    """):
        print(row["status"], row["amount"])

    print("\nHandoff statuses:")
    for row in con.execute("""
        SELECT status, COUNT(*) AS amount
        FROM process_handoffs
        GROUP BY status
    """):
        print(row["status"], row["amount"])

    checks = [
        integrity == "ok",
        not duplicates,
        not orphaned,
        not missing,
        payload_ok,
        status_ok,
        metadata_ok
    ]

    print("\nFINAL:", "PASS" if all(checks) else "FAIL")

finally:
    con.close()
