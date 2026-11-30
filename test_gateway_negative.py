import json
import time
import secrets
import hmac
import hashlib
import urllib.request
import urllib.error
from pathlib import Path

key = Path.home() / ".config/zemala/webhook.secret"
secret = bytes.fromhex(key.read_text().strip())

url = "http://127.0.0.1:8090/webhook"

body = json.dumps(
    {"action": "LEDGER_VERIFY"},
    separators=(",", ":")
).encode()

def sign(timestamp, nonce):
    message = (
        body + b"." +
        timestamp.encode() + b"." +
        nonce.encode()
    )
    return hmac.new(
        secret, message, hashlib.sha256
    ).hexdigest()

def run_negative_test(name, timestamp, nonce=None, signature=None):
    headers = {
        "Content-Type": "application/json",
        "X-ZEMALA-Timestamp": timestamp,
    }

    if nonce is not None:
        headers["X-ZEMALA-Nonce"] = nonce

    if signature is not None:
        headers["X-ZEMALA-Signature"] = signature

    req = urllib.request.Request(
        url, data=body, headers=headers, method="POST"
    )

    try:
        with urllib.request.urlopen(req) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code

    result = "PASS" if status == 401 else "FAIL"
    print(f"{name}: HTTP {status} – {result}")

if __name__ == "__main__":
    old_time = str(int(time.time()) - 600)
    nonce1 = secrets.token_hex(16)

    run_negative_test(
        "Abgelaufener Zeitstempel",
        old_time,
        nonce1,
        sign(old_time, nonce1)
    )

    now = str(int(time.time()))
    nonce2 = secrets.token_hex(16)

    run_negative_test(
        "Ungültige HMAC-Signatur",
        now,
        nonce2,
        "0" * 64
    )

    run_negative_test(
        "Fehlende Nonce",
        now,
        None,
        sign(now, secrets.token_hex(16))
    )
