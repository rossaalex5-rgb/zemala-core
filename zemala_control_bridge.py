import json
import os
import time
import hashlib

LEDGER_FILE = "clean_ledger.jsonl"
STATE_FILE = "zemala_control_state.json"

def init_state():
    state = {
        "node": "EDGE_NODE_SNAPDRAGON_888",
        "mode": "BIDIRECTIONAL_VOXEL_SYNC",
        "status": "ACTIVE",
        "last_command": None,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

def append_control_action(action_type, payload):
    entries = []
    if os.path.exists(LEDGER_FILE):
        with open(LEDGER_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    entries.append(json.loads(line.strip()))
    
    index = len(entries)
    previous_hash = entries[-1]["hash"] if entries else "0" * 64
    
    block_data = {
        "index": index,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "previous_hash": previous_hash,
        "payload": {
            "action": action_type,
            "data": payload,
            "source": "BIDIRECTIONAL_CONTROL_INTERFACE"
        }
    }
    
    canonical_json = json.dumps(block_data, sort_keys=True)
    block_hash = hashlib.sha256(canonical_json.encode('utf-8')).hexdigest()
    
    new_block = {
        **block_data,
        "hash": block_hash,
        "status": "PASS"
    }
    
    with open(LEDGER_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(new_block) + "\n")
        
    print(f"✔ Control action '{action_type}' committed as Block #{index}. Hash: {block_hash[:16]}...")

if __name__ == "__main__":
    init_state()
    print("🚀 Bidirectional control interface initialized.")
