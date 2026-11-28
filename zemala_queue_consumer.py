#!/usr/bin/env python3

import argparse
import json
import sqlite3
import time
import uuid
import os

from pathlib import Path

BASE = Path.home() / ".config" / "zemala"
DB = BASE / "command_gateway.sqlite3"

ALLOWED_ACTIONS = {
    "LEDGER_VERIFY",
    "WATCHDOG_STATUS",
}

PROCESS_SPACE = "ZEMALA"
EVENT_TYPE = "PROCESS_INSTANCE_HANDOFF"
HANDLING_MODE = "REPRESENTATIVE_PROCESSING"

OPERATIONS = ["READ", "RECONSTRUCT", "EVALUATE", "RETURN"]

CONSTRAINTS = [
    "PRESERVE_SOURCE",
    "NO_UNAUTHORIZED_STATE_CHANGE",
    "NO_SHELL_EXECUTION",
]


def connect():
    con = sqlite3.connect(
        str(DB),
        timeout=10,
        isolation_level=None
    )
    con.execute("PRAGMA busy_timeout=10000")
    return con


def initialize():
    if not DB.is_file():
        raise RuntimeError("Gateway database not found")

    con = connect()
    try:
        con.execute("""
            CREATE TABLE IF NOT EXISTS process_handoffs (
                id TEXT PRIMARY KEY,
                command_id TEXT NOT NULL UNIQUE,
                event_type TEXT NOT NULL,
                instance_type TEXT NOT NULL,
                process_space TEXT NOT NULL,
                handling_mode TEXT NOT NULL,
                operations TEXT NOT NULL,
                constraints_json TEXT NOT NULL,
                payload TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at INTEGER NOT NULL
            )
        """)
    finally:
        con.close()


def validate(action, payload):
    if action not in ALLOWED_ACTIONS:
        return False

    try:
        data = json.loads(payload)
    except (ValueError, TypeError):
        return False

    if not isinstance(data, dict):
        return False

    return data.get("action") == action


def consume(limit=50, dry_run=False):
    con = connect()
    processed = 0
    rejected = 0

    try:
        while processed + rejected < limit:

            con.execute("BEGIN IMMEDIATE")

            row = con.execute("""
                SELECT id, action, payload, status
                FROM command_queue
                WHERE status = 'RECEIVED'
                ORDER BY created_at ASC, id ASC
                LIMIT 1
            """).fetchone()

            if row is None:
                con.commit()
                break

            command_id, action, payload, status = row

            if not validate(action, payload):
                if dry_run:
                    print("WOULD_REJECT:", command_id)
                    con.rollback()
                    rejected += 1
                    continue

                con.execute("""
                    UPDATE command_queue
                    SET status = 'REJECTED'
                    WHERE id = ? AND status = 'RECEIVED'
                """, (command_id,))

                con.commit()
                rejected += 1
                print("REJECTED:", command_id)
                continue

            if dry_run:
                print("WOULD_HANDOFF:", command_id, action)
                con.rollback()
                processed += 1
                continue

            handoff_id = str(uuid.uuid4())
            now = int(time.time())

            con.execute("""
                INSERT OR IGNORE INTO process_handoffs (
                    id,
                    command_id,
                    event_type,
                    instance_type,
                    process_space,
                    handling_mode,
                    operations,
                    constraints_json,
                    payload,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                handoff_id,
                command_id,
                EVENT_TYPE,
                "LOCAL_PROCESS_SPACE",
                PROCESS_SPACE,
                HANDLING_MODE,
                json.dumps(OPERATIONS),
                json.dumps(CONSTRAINTS),
                payload,
                "PENDING",
                now
            ))

            con.execute("""
                UPDATE command_queue
                SET status = 'HANDOFF_PENDING'
                WHERE id = ? AND status = 'RECEIVED'
            """, (command_id,))

            con.commit()

            processed += 1
            print("HANDOFF_PENDING:", command_id)

    except Exception:
        con.rollback()
        raise

    finally:
        con.close()

    print(json.dumps({
        "consumer": "ZEMALA_QUEUE_CONSUMER",
        "processed": processed,
        "rejected": rejected,
        "dry_run": dry_run,
        "shell_execution": False
    }, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.limit < 1 or args.limit > 500:
        raise SystemExit("Limit must be between 1 and 500")

    initialize()
    consume(args.limit, args.dry_run)


if __name__ == "__main__":
    main()
