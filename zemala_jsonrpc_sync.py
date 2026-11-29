#!/usr/bin/env python3
"""
ZEMALA JSON-RPC Instance Synchronization Script
Synchronizes ZEMALA SSOT ledger state and observation records across distributed instances via JSON-RPC.
"""
import json
import urllib.request
import urllib.error
import pathlib

LEDGER_PATH = pathlib.Path("core/ledger.jsonl")
RPC_ENDPOINT = "http://localhost:8080/jsonrpc"

def call_jsonrpc(method, params=None):
    payload = {
        "jsonrpc": "2.0",
        "method": method,
        "params": params or {},
        "id": 1
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        RPC_ENDPOINT,
        data=data,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result
    except urllib.error.URLError as e:
        return {"error": str(e)}

def sync_instances():
    print("🔄 [JSON-RPC SYNC] Initiating synchronization across ZEMALA instances...")
    
    # Read local ledger tail
    local_blocks = []
    if LEDGER_PATH.exists():
        with open(LEDGER_PATH, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        local_blocks.append(json.loads(line))
                    except:
                        pass
                        
    latest_block = local_blocks[-1] if local_blocks else None
    print(f"📦 Local ledger loaded. Total blocks: {len(local_blocks)}")
    
    # Invoke remote JSON-RPC sync method
    response = call_jsonrpc("zemala.syncLedger", {"latest_index": latest_block.get("index") if latest_block else 0})
    print("📡 JSON-RPC Response:", json.dumps(response, indent=2))
    return response

if __name__ == "__main__":
    sync_instances()
