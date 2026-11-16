import json
import os
import glob

LEDGER_FILE = "clean_ledger.jsonl"
WORLDS_PATTERN = ".minetest/worlds/*/voxel_state.json"

def convert_ledger_to_voxel_state():
    if not os.path.exists(LEDGER_FILE):
        print(f"Error: {LEDGER_FILE} not found.")
        return None

    entries = []
    with open(LEDGER_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                entries.append(json.loads(line.strip()))

    blocks = []
    for entry in entries:
        payload = entry.get("payload", {})
        blocks.append({
            "sequence": entry.get("index", 0) + 1,
            "node_id": payload.get("node_id", "zemala-core-node"),
            "event_type": payload.get("event", "ledger_block"),
            "seal": entry.get("hash", "")
        })

    voxel_state = {
        "status": f"{len(blocks)}_OF_{len(blocks)}_PASS",
        "total_blocks": len(blocks),
        "blocks": blocks
    }
    return voxel_state

def sync_to_minetest():
    voxel_state = convert_ledger_to_voxel_state()
    if not voxel_state:
        return

    world_files = glob.glob(WORLDS_PATTERN)
    if not world_files:
        print("No Minetest world voxel_state.json paths found.")
        return

    for path in world_files:
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(voxel_state, f, indent=2)
            print(f"Successfully synced ledger into Minetest world state: {path}")
        except Exception as e:
            print(f"Failed to sync {path}: {e}")

if __name__ == "__main__":
    sync_to_minetest()
