#!/usr/bin/env python3

import os
import re
import json
import hmac
import time
import uuid
import sqlite3
import hashlib
import stat

from pathlib import Path
from flask import Flask, request, jsonify

# ZEMALA configuration
BASE = Path.home() / ".config" / "zemala"
KEY_FILE = BASE / "webhook.secret"
DB_FILE = BASE / "command_gateway.sqlite3"

HOST = "127.0.0.1"
PORT = 8090
MAX_AGE = 300
MAX_BODY = 65536

ALLOWED_ACTIONS = {
    "LEDGER_VERIFY",
    "WATCHDOG_STATUS",
}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_BODY


def load_secret():
    if not KEY_FILE.is_file():
        raise RuntimeError("Secret unavailable")

    mode = stat.S_IMODE(KEY_FILE.stat().st_mode)
    if mode & 0o077:
        raise RuntimeError("Secret permissions are insecure")

    raw = KEY_FILE.read_text(encoding="ascii").strip()

    if not re.fullmatch(r"[0-9a-fA-F]{64}", raw):
        raise RuntimeError("Invalid secret format")

    return bytes.fromhex(raw)


def connect_db():
    con = sqlite3.connect(
        str(DB_FILE),
        timeout=10,
        isolation_level=None
    )
    con.execute("PRAGMA busy_timeout=10000")
    return con


def initialize_db():
    BASE.mkdir(parents=True, exist_ok=True)

    con = connect_db()
    try:
        con.execute("""
            CREATE TABLE IF NOT EXISTS used_nonces (
                nonce TEXT PRIMARY KEY,
                created_at INTEGER NOT NULL
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS command_queue (
                id TEXT PRIMARY KEY,
                action TEXT NOT NULL,
                payload TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at INTEGER NOT NULL
            )
        """)
    finally:
        con.close()


def verify_signature(raw_body, timestamp, nonce, signature):
    try:
        secret = load_secret()

        # Canonical signing format:
        # raw HTTP body + "." + timestamp + "." + nonce
        message = (
            raw_body
            + b"."
            + timestamp.encode("ascii")
            + b"."
            + nonce.encode("ascii")
        )

        expected = hmac.new(
            secret,
            message,
            hashlib.sha256
        ).hexdigest()

        supplied = signature.removeprefix("sha256=").lower()

        if not re.fullmatch(r"[0-9a-f]{64}", supplied):
            return False

        return hmac.compare_digest(expected, supplied)

    except Exception:
        return False


@app.get("/health")
def health():
    try:
        load_secret()

        con = connect_db()
        try:
            con.execute("SELECT 1").fetchone()

            tables = {
                row[0]
                for row in con.execute("""
                    SELECT name
                    FROM sqlite_master
                    WHERE type='table'
                """)
            }

            required = {
                "used_nonces",
                "command_queue"
            }

            if not required.issubset(tables):
                raise RuntimeError("Database schema incomplete")

        finally:
            con.close()

        return jsonify({
            "status": "OK",
            "service": "ZEMALA Command Gateway",
            "database": "CONNECTED",
            "authentication": "HMAC-SHA256",
            "execution": "NOT_AUTHORIZED"
        }), 200

    except Exception:
        return jsonify({
            "status": "DEGRADED",
            "service": "ZEMALA Command Gateway"
        }), 503


@app.post("/webhook")
def webhook():
    raw_body = request.get_data(cache=True)

    timestamp = request.headers.get(
        "X-ZEMALA-Timestamp", ""
    )

    nonce = request.headers.get(
        "X-ZEMALA-Nonce", ""
    )

    signature = request.headers.get(
        "X-ZEMALA-Signature", ""
    )

    # Timestamp validation
    if not timestamp.isdigit():
        return jsonify({"error": "INVALID_TIMESTAMP"}), 401

    current_time = int(time.time())

    if abs(current_time - int(timestamp)) > MAX_AGE:
        return jsonify({"error": "TIMESTAMP_EXPIRED"}), 401

    # Nonce validation: 32-128 hexadecimal characters
    if (
        not re.fullmatch(r"[0-9a-fA-F]{32,128}", nonce)
        or len(nonce) % 2 != 0
    ):
        return jsonify({"error": "INVALID_NONCE"}), 401

    # HMAC authentication
    if not verify_signature(
        raw_body,
        timestamp,
        nonce,
        signature
    ):
        return jsonify({"error": "INVALID_SIGNATURE"}), 401

    # JSON validation
    try:
        data = json.loads(raw_body)

        if not isinstance(data, dict):
            raise ValueError("JSON object required")

        action = data.get("action")

        if not isinstance(action, str):
            raise ValueError("Action required")

    except (ValueError, UnicodeDecodeError):
        return jsonify({"error": "INVALID_JSON"}), 400

    # Action authorization
    if action not in ALLOWED_ACTIONS:
        return jsonify({"error": "ACTION_NOT_ALLOWED"}), 403

    process_id = str(uuid.uuid4())

    con = None

    try:
        con = connect_db()
        con.execute("BEGIN IMMEDIATE")

        # Remove expired nonce records
        con.execute(
            "DELETE FROM used_nonces WHERE created_at < ?",
            (current_time - 86400,)
        )

        # Atomic replay protection
        con.execute(
            """
            INSERT INTO used_nonces (nonce, created_at)
            VALUES (?, ?)
            """,
            (nonce, current_time)
        )

        # Persist command without executing it
        con.execute(
            """
            INSERT INTO command_queue
            (id, action, payload, status, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                process_id,
                action,
                json.dumps(
                    data,
                    sort_keys=True,
                    separators=(",", ":"),
                    ensure_ascii=False
                ),
                "RECEIVED",
                current_time
            )
        )

        con.commit()

        return jsonify({
            "status": "AUTHORIZED_QUEUED",
            "process_id": process_id,
            "action": action,
            "execution": "NOT_STARTED"
        }), 202

    except sqlite3.IntegrityError:
        if con:
            con.rollback()

        return jsonify({
            "error": "REPLAY_DETECTED"
        }), 409

    except Exception:
        if con:
            con.rollback()

        return jsonify({
            "error": "DATABASE_FAILURE"
        }), 503

    finally:
        if con:
            con.close()


if __name__ == "__main__":
    initialize_db()

    app.run(
        host=HOST,
        port=PORT,
        debug=False,
        threaded=True
    )
