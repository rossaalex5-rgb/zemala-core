import http.server
import socketserver
import json
import os
import hashlib
import time
from datetime import datetime, timezone
import subprocess
import threading

PORT = 8000
LEDGER_FILE = "clean_ledger.jsonl"
SECRET_KEY = b"zemala-secure-shared-secret"

# Local Edge Model Configuration (Qwen 2.5 Coder 3B / Llama 3.2 3B Instruct)
LOCAL_MODEL_ENDPOINT = "http://localhost:8080/v1/chat/completions"
LOCAL_MODEL_NAME = "llama-3.2-3b-instruct"
FALLBACK_MODEL = "qwen-2.5-coder-3b"
POLL_INTERVAL_SECONDS = 3.47

def compute_hash(block_data):
    canonical = json.dumps(block_data, sort_keys=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def append_block_to_ledger(payload):
    entries = []
    if os.path.exists(LEDGER_FILE):
        with open(LEDGER_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    entries.append(json.loads(line.strip()))
    
    index = len(entries)
    previous_hash = entries[-1]["hash"] if entries else "0" * 64
    timestamp = datetime.now(timezone.utc).isoformat()
    
    block_data = {
        "index": index,
        "timestamp": timestamp,
        "previous_hash": previous_hash,
        "payload": payload
    }
    block_hash = compute_hash(block_data)
    block_data["hash"] = block_hash
    
    with open(LEDGER_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(block_data) + "\n")
    
    print(f"[ORCHESTRATOR] ✔ Ingested new payload into block #{index} (Hash: {block_hash[:16]}...)")
    return block_data

class VoxelOrchestratorHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == "/ingest":
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            try:
                payload = json.loads(body.decode("utf-8"))
            except json.JSONDecodeError:
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Invalid JSON payload"}).encode("utf-8"))
                return
            
            # Append to ledger & trigger voxel pipeline
            new_block = append_block_to_ledger(payload)
            
            # Trigger voxel 3d update
            try:
                subprocess.run(["python3", "zemala_voxel_3d.py"], check=False)
            except Exception as e:
                print(f"[ORCHESTRATOR] Warning: Failed to trigger voxel generator: {e}")
            
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "status": "SUCCESS",
                "message": "Payload ingested and dispatched to voxel pipeline",
                "block": new_block
            }, indent=2).encode("utf-8"))
        else:
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Endpoint not found. Use POST /ingest"}).encode("utf-8"))

    def do_GET(self):
        if self.path == "/status" or self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "system": "ZEMALA_VOXEL_ORCHESTRATOR",
                "status": "RUNNING",
                "endpoint": "http://localhost:8000/ingest",
                "local_model": LOCAL_MODEL_NAME,
                "fallback_model": FALLBACK_MODEL,
                "endpoint_url": LOCAL_MODEL_ENDPOINT,
                "poll_interval_seconds": POLL_INTERVAL_SECONDS
            }, indent=2).encode("utf-8"))
        else:
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Not found"}).encode("utf-8"))

    def log_message(self, format, *args):
        return

def run_background_services():
    print("[ORCHESTRATOR] Starting background watchdogs and sync loops...")
    # Start voxel watch loop in background thread
    def watch_loop():
        while True:
            try:
                subprocess.run(["python3", "voxel_watch_loop.py"], check=False)
            except Exception as e:
                print(f"[ORCHESTRATOR] Watch loop error: {e}")
            time.sleep(10)
    
    t = threading.Thread(target=watch_loop, daemon=True)
    t.start()

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

if __name__ == "__main__":
    print(f"🚀 Starting ZEMALA Voxel Orchestrator on http://localhost:8000 ...")
    run_background_services()
    with ReusableTCPServer(("", PORT), VoxelOrchestratorHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[ORCHESTRATOR] Orchestrator stopped.")
