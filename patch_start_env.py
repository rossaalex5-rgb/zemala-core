#!/usr/bin/env python3
import os
import shutil
import subprocess
import tempfile
import difflib
from pathlib import Path
from datetime import datetime

base = Path(__file__).resolve().parent
target = base / "start_zemala.sh"
env_file = base / ".env"

def abort(message):
    raise RuntimeError(message)

if not target.is_file() or not env_file.is_file():
    abort("Startskript oder .env fehlt.")

if env_file.stat().st_mode & 0o077:
    abort(".env ist nicht ausreichend geschützt. Erwartet: Berechtigung 600.")

original = target.read_text(encoding="utf-8")

anchor = "cd ~/zemala-core || exit 1\n"

if original.count(anchor) != 1:
    abort("Projektverzeichnis-Anker nicht eindeutig.")

if "ZEMALA_API_TOKEN" in original:
    abort("Token-Integration möglicherweise bereits vorhanden.")

block = '''
# ZEMALA Security: lokale Umgebung laden
ENV_FILE="$PWD/.env"

if [ ! -f "$ENV_FILE" ]; then
    echo "[ZEMALA] ERROR: .env fehlt."
    exit 1
fi

set -a
. "$ENV_FILE"
set +a

if [ -z "${ZEMALA_API_TOKEN:-}" ]; then
    echo "[ZEMALA] ERROR: ZEMALA_API_TOKEN fehlt."
    exit 1
fi

echo "[ZEMALA] Environment und API-Token vorhanden."
'''

patched = original.replace(anchor, anchor + block, 1)

backup = target.with_name(
    "start_zemala.sh.backup." +
    datetime.now().strftime("%Y%m%d_%H%M%S_%f")
)

shutil.copy2(target, backup)

fd, temp_name = tempfile.mkstemp(
    prefix=".start_patch_",
    dir=str(base)
)

try:
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(patched)
        f.flush()
        os.fsync(f.fileno())

    os.chmod(temp_name, target.stat().st_mode)
    os.replace(temp_name, target)

    check = subprocess.run(
        ["bash", "-n", str(target)],
        capture_output=True,
        text=True
    )

    if check.returncode != 0:
        abort("bash -n fehlgeschlagen: " + check.stderr)

except Exception:
    if os.path.exists(temp_name):
        os.unlink(temp_name)

    shutil.copy2(backup, target)
    abort("Patch fehlgeschlagen. Original wiederhergestellt.")

print("PATCH PASS")
print("BACKUP:", backup)
print("BASH SYNTAX: PASS")
print("RUNTIME: NOT STARTED")

print("\n=== DIFF ===")
print("".join(difflib.unified_diff(
    original.splitlines(True),
    patched.splitlines(True),
    fromfile="start_zemala.sh (original)",
    tofile="start_zemala.sh (patched)"
)))
