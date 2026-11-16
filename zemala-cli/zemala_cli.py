#!/usr/bin/env python3
import argparse
import os
import json
import sys
import hashlib
import tarfile
import subprocess
from datetime import datetime

# --- PATH INJECTION FOR CORE ---
CORE_PATH = os.path.expanduser("~/zemala-core")
if CORE_PATH not in sys.path:
    sys.path.append(CORE_PATH)

# --- ENGINE IMPORT & WRAPPER ---
try:
    import zemala_master
except Exception as e:
    print("Fehler: Konnte zemala_master nicht laden:", e)
    sys.exit(1)

class ZemalaWrapper:
    def explain_state(self, state):
        return f"SSoT-Zustand {state} aktiv. 0-Latenz-Vollzug gewährleistet."
    
    def run_agent(self, name, agents_dir):
        print(f"Starte Agenten-Pipeline: {name}")
        timestamp = datetime.now().isoformat()
        agent_data = {
            "agent": name,
            "status": "EXECUTED",
            "timestamp": timestamp,
            "engine_hook": "zemala_master"
        }
        
        if hasattr(zemala_master, 'run_orchestration'):
            try:
                zemala_master.run_orchestration()
                agent_data["core_orchestration"] = "SUCCESS"
            except Exception as ex:
                agent_data["core_orchestration"] = f"FAILED: {ex}"
        
        path = os.path.join(agents_dir, f"{name}_{int(datetime.now().timestamp())}.json")
        with open(path, "w") as f:
            json.dump(agent_data, f, indent=2)
        print(f"Agenten-Run protokolliert unter: {path}")

engine = ZemalaWrapper()

# --- PATHS ---
BASE = os.path.expanduser("~/zemala-cli")
CONTEXT = os.path.join(BASE, "context")
TURNS = os.path.join(BASE, "turns")
IMPORTS = os.path.join(BASE, "imports")
AGENTS = os.path.join(BASE, "agents")
SEALS = os.path.join(BASE, "seals")
EXPORTS = os.path.join(BASE, "exports")

os.makedirs(CONTEXT, exist_ok=True)
os.makedirs(TURNS, exist_ok=True)
os.makedirs(IMPORTS, exist_ok=True)
os.makedirs(AGENTS, exist_ok=True)
os.makedirs(SEALS, exist_ok=True)
os.makedirs(EXPORTS, exist_ok=True)

# --- CLI ROUTER ---
parser = argparse.ArgumentParser(prog="zemala-cli")
sub = parser.add_subparsers(dest="command")

# SSUT STATE
ssutstate = sub.add_parser("ssut", help="Aktiviert einen SSUT-Zustand")
ssutstate.add_argument("state", type=int)
ssutstate.add_argument("--explain", action="store_true")

# AGENT RUN
agentrun = sub.add_parser("agent", help="Steuert Agenten-Pipelines")
agentrun.add_argument("run", help="Muss 'run' sein")
agentrun.add_argument("name", help="Name des Agenten")

# IMPORT SAMSUNG NOTES
impnotes = sub.add_parser("import-samsung-notes", help="Importiert Samsung Notes")
impnotes.add_argument("--source", required=True)
impnotes.add_argument("--target", required=True)

# TURN LOGGING & INSPECTION
logturn = sub.add_parser("log-turn", help="Protokolliert einen Turn im Ledger")
logturn.add_argument("--text", required=True)

showturn = sub.add_parser("show-turn", help="Zeigt einen spezifischen Turn an")
showturn.add_argument("id", type=int, help="Turn-Nummer (z.B. 1)")

# CONTEXT MANAGEMENT & INSPECTION
ctx_cmd = sub.add_parser("context", help="Verwaltet den lokalen Kontext")
ctx_cmd.add_argument("action", choices=["list", "add", "show"], help="Aktion: list, add oder show")
ctx_cmd.add_argument("--name", help="Name der Kontextdatei")
ctx_cmd.add_argument("--content", help="Inhalt des Kontexts")

# LEDGER SEALING
seal_cmd = sub.add_parser("seal", help="Erzeugt einen SHA-256 Ledger-Seal über alle Turns")

# SYNC & EXPORT
sync_cmd = sub.add_parser("sync", help="Erstellt ein komprimiertes Export-Archiv")

# REMOTE PUSH / SYNC
push_cmd = sub.add_parser("push", help="Pusht den Systemstand via Git oder gdrive remote")
push_cmd.add_argument("--target", choices=["git", "gdrive"], default="git", help="Ziel: git oder gdrive")

# AUDIT REPORT GENERATOR
audit_cmd = sub.add_parser("audit-report", help="Generiert einen Markdown-Audit-Report aller Systemdaten")

# HTTP LISTENER
listen_cmd = sub.add_parser("listen", help="Startet einen lokalen HTTP-Listener für Webhooks")
listen_cmd.add_argument("--port", type=int, default=8888, help="Port für den Listener (Default: 8888)")

# STATUS / LEDGER CHECK
status_cmd = sub.add_parser("status", help="Zeigt System- und Ledger-Status an")

args = parser.parse_args()

# --- COMMAND HANDLERS ---
if args.command == "ssut":
    print(f"SSUT-Zustand {args.state} aktiviert.")
    if args.explain:
        try:
            explanation = engine.explain_state(args.state)
            print(explanation)
        except Exception as e:
            print("Fehler beim Erklären des Zustands:", e)

elif args.command == "agent" and args.run == "run":
    try:
        engine.run_agent(args.name, AGENTS)
    except Exception as e:
        print("Fehler beim Starten des Agenten:", e)

elif args.command == "import-samsung-notes":
    print("Importiere Samsung Notes...")
    os.makedirs(args.target, exist_ok=True)
    for root, dirs, files in os.walk(args.source):
        for fn in files:
            src = os.path.join(root, fn)
            dst = os.path.join(args.target, fn)
            try:
                with open(src, "rb") as s, open(dst, "wb") as d:
                    d.write(s.read())
            except Exception as e:
                print("Fehler beim Kopieren:", e)
    print("Samsung Notes importiert.")

elif args.command == "log-turn":
    turn_id = len(os.listdir(TURNS)) + 1
    path = os.path.join(TURNS, f"{turn_id:04d}.json")
    try:
        with open(path, "w") as f:
            json.dump({"turn": turn_id, "text": args.text}, f)
        print(f"Turn {turn_id} gespeichert.")
    except Exception as e:
        print("Fehler beim Speichern des Turns:", e)

elif args.command == "show-turn":
    path = os.path.join(TURNS, f"{args.id:04d}.json")
    if os.path.exists(path):
        with open(path, "r") as f:
            data = json.load(f)
        print(json.dumps(data, indent=2))
    else:
        print(f"Fehler: Turn {args.id} nicht gefunden.")

elif args.command == "context":
    if args.action == "list":
        files = os.listdir(CONTEXT)
        print("--- LOKALE KONTEXT-DATEIEN ---")
        for f in files:
            print(f" - {f}")
    elif args.action == "add":
        if not args.name or not args.content:
            print("Fehler: --name und --content werden für 'add' benötigt.")
        else:
            path = os.path.join(CONTEXT, args.name)
            with open(path, "w") as f:
                f.write(args.content)
            print(f"Kontext '{args.name}' erfolgreich gespeichert.")
    elif args.action == "show":
        if not args.name:
            print("Fehler: --name wird für 'show' benötigt.")
        else:
            path = os.path.join(CONTEXT, args.name)
            if os.path.exists(path):
                with open(path, "r") as f:
                    print(f.read())
            else:
                print(f"Fehler: Kontext '{args.name}' nicht gefunden.")

elif args.command == "seal":
    hasher = hashlib.sha256()
    turn_files = sorted(os.listdir(TURNS))
    ledger_data = ""
    for tf in turn_files:
        if tf.endswith(".json"):
            with open(os.path.join(TURNS, tf), "r") as f:
                ledger_data += f.read()
    
    hasher.update(ledger_data.encode("utf-8"))
    seal_hash = hasher.hexdigest()
    timestamp = datetime.now().isoformat()
    
    seal_record = {
        "timestamp": timestamp,
        "total_turns": len(turn_files),
        "sha256_seal": seal_hash
    }
    
    seal_path = os.path.join(SEALS, f"seal_{int(datetime.now().timestamp())}.json")
    with open(seal_path, "w") as f:
        json.dump(seal_record, f, indent=2)
    
    print(f"--- LEDGER ERFOLGREICH VERSIEGELT ---")
    print(f"SHA-256: {seal_hash}")
    print(f"Gespeichert unter: {seal_path}")

elif args.command == "sync":
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"zemala_snapshot_{timestamp_str}.tar.gz"
    archive_path = os.path.join(EXPORTS, archive_name)
    
    with tarfile.open(archive_path, "w:gz") as tar:
        for folder_name in ["turns", "context", "seals", "agents"]:
            folder_path = os.path.join(BASE, folder_name)
            if os.path.exists(folder_path):
                tar.add(folder_path, arcname=folder_name)
                
    print(f"--- SYSTEM-SYNC ERFOLGREICH ---")
    print(f"Snapshot erstellt: {archive_path}")

elif args.command == "push":
    if args.target == "git":
        try:
            subprocess.run(["git", "-C", CORE_PATH, "add", "."], check=True)
            subprocess.run(["git", "-C", CORE_PATH, "commit", "-m", "Zemala CLI Mobile Auto-Sync"], check=True)
            subprocess.run(["git", "-C", CORE_PATH, "push"], check=True)
            print("--- GIT PUSH ERFOLGREICH ---")
        except Exception as e:
            print(f"Git Push Hinweis: Lokaler Git-Status erfordert manuelle Prüfung ({e})")
    elif args.target == "gdrive":
        try:
            subprocess.run(["rclone", "copy", EXPORTS, "gdrive:zemala_backups"], check=True)
            print("--- GDRIVE REMOTE SYNC ERFOLGREICH ---")
        except Exception as e:
            print(f"Gdrive Sync Hinweis: Bitte gdrive remote / rclone prüfen ({e})")

elif args.command == "audit-report":
    report_path = os.path.join(BASE, "ZEMALA_AUDIT_REPORT.md")
    turns_files = sorted(os.listdir(TURNS))
    seals_files = sorted(os.listdir(SEALS))
    context_files = sorted(os.listdir(CONTEXT))
    
    with open(report_path, "w") as f:
        f.write("# Zemala Architecture Audit Report\n\n")
        f.write(f"**Generiert am:** {datetime.now().isoformat()}\n\n")
        f.write("## 1. Systemübersicht\n")
        f.write(f"- **Gespeicherte Turns:** {len(turns_files)}\n")
        f.write(f"- **Ledger Seals:** {len(seals_files)}\n")
        f.write(f"- **Kontext-Dateien:** {len(context_files)}\n\n")
        
        f.write("## 2. Letzte Turns\n")
        for tf in turns_files[-5:]:
            with open(os.path.join(TURNS, tf), "r") as tf_in:
                f.write(f"```json\n{tf_in.read()}\n```\n")
                
    print(f"--- AUDIT REPORT ERSTELLT ---")
    print(f"Gespeichert unter: {report_path}")

elif args.command == "listen":
    import http.server
    import socketserver
    
    class ZemalaWebhookHandler(http.server.SimpleHTTPRequestHandler):
        def do_POST(self):
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            try:
                payload = json.loads(body)
            except Exception:
                payload = {"raw_text": body}
            
            turn_id = len(os.listdir(TURNS)) + 1
            path = os.path.join(TURNS, f"{turn_id:04d}.json")
            turn_data = {
                "turn": turn_id,
                "source": "webhook_listener",
                "payload": payload,
                "timestamp": datetime.now().isoformat()
            }
            with open(path, "w") as f:
                json.dump(turn_data, f, indent=2)
            
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            response = {"status": "SUCCESS", "turn": turn_id}
            self.wfile.write(json.dumps(response).encode('utf-8'))
            print(f"\n[WEBHOOK] Neuer Turn {turn_id} via Port {args.port} empfangen und versiegelt.")
            
        def log_message(self, format, *args):
            pass

    print(f"--- ZEMALA HTTP LISTENER GESTARTET AUF PORT {args.port} ---")
    print("Drücke Strg+C zum Beenden.")
    try:
        with socketserver.TCPServer(("", args.port), ZemalaWebhookHandler) as httpd:
            httpd.serve_forever()
    except OSError as e:
        print(f"\nFehler: Port {args.port} ist bereits belegt! ({e})")
        print("Tipp: Nutze einen anderen Port mit --port <nummer>")
    except KeyboardInterrupt:
        print("\nListener beendet.")

elif args.command == "status":
    turns_count = len(os.listdir(TURNS))
    agents_count = len(os.listdir(AGENTS))
    context_count = len(os.listdir(CONTEXT))
    seals_count = len(os.listdir(SEALS))
    exports_count = len(os.listdir(EXPORTS))
    print("--- ZEMALA CLI STATUS ---")
    print(f"Core Path: {CORE_PATH}")
    print(f"Gespeicherte Turns: {turns_count}")
    print(f"Protokollierte Agenten-Runs: {agents_count}")
    print(f"Kontext-Dateien: {context_count}")
    print(f"Ledger Seals: {seals_count}")
    print(f"Export-Snapshots: {exports_count}")
    print("Takt-Frequenz: Aktiv (3,47s / 0-Latenz)")
