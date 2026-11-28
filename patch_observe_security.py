#!/usr/bin/env python3
import ast
import difflib
import os
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
BRIDGE = BASE / "bridge.py"
SECURITY = BASE / "bridge_security.py"

def abort(message):
    raise RuntimeError(message)

def atomic_write(path, content):
    fd, temp_name = tempfile.mkstemp(
        prefix=".bridge_patch_",
        dir=str(path.parent)
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(temp_name, path.stat().st_mode)
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)

def main():
    if not BRIDGE.is_file() or not SECURITY.is_file():
        abort("bridge.py oder bridge_security.py fehlt.")

    original = BRIDGE.read_text(encoding="utf-8")

    # Exakte Vorbedingungen
    if original.count('@app.route("/observe",methods=["POST"])') != 1:
        abort("Abbruch: /observe ist nicht eindeutig.")

    if original.count("write_observation(data)") != 1:
        abort("Abbruch: Writer-Aufruf nicht eindeutig.")

    if "obs_write_observation" in original:
        abort("Abbruch: unerwarteter obs_write_observation-Aufruf.")

    try:
        ast.parse(original)
        security_source = SECURITY.read_text(encoding="utf-8")
        security_tree = ast.parse(security_source)
    except Exception as exc:
        abort(f"Python-Quelldatei nicht lesbar oder syntaktisch ungültig: {exc}")

    security_names = {
        node.name for node in security_tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }

    if not {"require_api_token", "validate_observe_request",
            "configure_bridge_security"}.issubset(security_names):
        abort("Security-Funktionen nicht vollständig vorhanden.")

    expected_import = (
        "from bridge_security import require_api_token, "
        "validate_observe_request, configure_bridge_security"
    )
    if original.count(expected_import) != 1:
        abort("Security-Import stimmt nicht exakt mit dem erwarteten Stand überein.")

    old_app = "app = Flask(__name__)"
    if original.count(old_app) != 1:
        abort("Flask-App-Initialisierung nicht eindeutig.")

    old_route = '''@app.route("/observe",methods=["POST"])
def observe():
    auth=request.headers.get("Authorization","")
    if auth != f"Bearer {API_TOKEN}":
        return jsonify(error="unauthorized"),401
    data=request.get_json() or {}
    if data.get("text")=="ping":
        return jsonify(status="alive"),200
    obs=write_observation(data)
    return jsonify(status="saved",observation=obs),200'''

    if original.count(old_route) != 1:
        abort("Abbruch: /observe-Implementierung weicht vom geprüften Original ab.")

    old_token = 'API_TOKEN = os.environ.get("ZEMALA_BRIDGE_TOKEN","changeme")'
    if original.count(old_token) != 1:
        abort("Alte Token-Konfiguration nicht eindeutig.")

    new_route = '''@app.route("/observe",methods=["POST"])
@require_api_token
def observe():
    # Bestehenden Ping-Healthcheck erhalten.
    ping_data = request.get_json(silent=True) if request.is_json else None
    if isinstance(ping_data, dict) and ping_data.get("text") == "ping":
        return jsonify(status="alive"),200

    data, error = validate_observe_request()
    if error:
        return error

    obs=write_observation(data)
    return jsonify(status="saved",observation=obs),200'''

    patched = original.replace(old_token + "\n", "", 1)
    patched = patched.replace(
        old_app,
        old_app + "\nconfigure_bridge_security(app)",
        1
    )
    patched = patched.replace(old_route, new_route, 1)

    # Invariante: Writer-Aufruf und Antwort bleiben exakt erhalten.
    if patched.count("obs=write_observation(data)") != 1:
        abort("Writer-Invariante verletzt.")

    if "return jsonify(status=" + '"saved",observation=obs),200' not in patched:
        abort("Originale Erfolgsantwort nicht erhalten.")

    try:
        ast.parse(patched)
    except SyntaxError as exc:
        abort(f"Patch erzeugt ungültige Python-Syntax: {exc}")

    backup = BRIDGE.with_name(
        "bridge.py.backup." + datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    )

    # Sicherung vor jeder Änderung.
    import shutil
    shutil.copy2(BRIDGE, backup)

    diff = "".join(difflib.unified_diff(
        original.splitlines(True),
        patched.splitlines(True),
        fromfile="bridge.py (original)",
        tofile="bridge.py (patched)"
    ))

    try:
        atomic_write(BRIDGE, patched)

        print("\n=== SYNTAXPRÜFUNG ===")
        result = subprocess.run(
            ["python", "-m", "py_compile",
             "bridge.py", "bridge_security.py"],
            cwd=str(BASE),
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            abort("py_compile fehlgeschlagen:\n" + result.stderr)

        print("PASS: beide Python-Dateien kompilierbar.")

    except Exception:
        print("\nFEHLER: Rollback wird ausgeführt.")
        atomic_write(BRIDGE, original)
        if BRIDGE.read_text(encoding="utf-8") != original:
            abort("KRITISCH: Rollback konnte nicht verifiziert werden.")
        print("PASS: Originaldatei wiederhergestellt.")
        raise

    print("\n=== BACKUP ===")
    print(backup)

    print("\n=== DIFF: NUR bridge.py ===")
    print(diff)

    print("\n=== ABSCHLUSS ===")
    print("PATCH PASS")
    print("Runtime wurde NICHT gestartet.")
    print("Ledger, Outbox, Handoffs und Runtime-Konfiguration unverändert.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nABBRUCH: {exc}", file=sys.stderr)
        sys.exit(1)
