import threading
import time
import urllib.request
import json
import socketserver
from voxel_orchestrator import VoxelOrchestratorHandler, ReusableTCPServer
PORT = 8001

def test_ingest():
    # Start server in background thread
    server = ReusableTCPServer(("", PORT), VoxelOrchestratorHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    
    time.sleep(1) # Wait for server to start
    
    url = f"http://localhost:{PORT}/ingest"
    payload = {"event": "integration_test", "status": "autonomous", "value": 100.0}
    
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            res_data = json.loads(response.read().decode("utf-8"))
            print("Response:", json.dumps(res_data, indent=2))
            assert res_data["status"] == "SUCCESS"
            assert res_data["block"]["payload"]["event"] == "integration_test"
            print("🎉 Orchestrator Ingest test PASSED successfully!")
    finally:
        server.shutdown()
        server.server_close()

if __name__ == "__main__":
    test_ingest()
