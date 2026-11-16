import http.server
import json
import os
import hashlib
import time
import subprocess

PORT = 8000
LEDGER_FILE = "clean_ledger.jsonl"

def append_block(payload):
    entries = []
    if os.path.exists(LEDGER_FILE):
        with open(LEDGER_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    entries.append(json.loads(line.strip()))
    
    index = len(entries)
    previous_hash = entries[-1]["hash"] if entries else "0" * 64
    timestamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    
    block_data = {
        "index": index,
        "timestamp": timestamp,
        "previous_hash": previous_hash,
        "payload": payload
    }
    
    computed_hash = hashlib.sha256(json.dumps(block_data, sort_keys=True).encode("utf-8")).hexdigest()
    
    new_block = {
        **block_data,
        "hash": computed_hash,
        "status": "PASS"
    }
    
    with open(LEDGER_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(new_block) + "\n")
        
    # Regenerate 3D Voxel Visualization
    subprocess.run(["python3", "zemala_voxel_3d.py"], check=False)
    return index, computed_hash

class IngestHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == "/ingest":
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            try:
                payload = json.loads(post_data.decode('utf-8'))
                index, block_hash = append_block(payload)
                
                response = {
                    "status": "SUCCESS",
                    "index": index,
                    "hash": block_hash
                }
                body = json.dumps(response, indent=2).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(body)
            except Exception as e:
                err_body = json.dumps({"status": "ERROR", "message": str(e)}).encode("utf-8")
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(err_body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, format, *args):
        return

if __name__ == "__main__":
    print(f"🚀 ZEMALA Ingestion Server running on port {PORT} (/ingest)...")
    server = http.server.HTTPServer(("0.0.0.0", PORT), IngestHandler)
    server.serve_forever()
