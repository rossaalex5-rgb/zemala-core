#!/usr/bin/env python3
import os
import json
import time

def main():
    print("=== MINETEST VOXEL AGENT ===")
    world_dir = os.path.expanduser("~/space/minetest_world")
    os.makedirs(world_dir, exist_ok=True)
    
    state_file = os.path.join(world_dir, "agent_state.json")
    state = {
        "agent": "Minetest Voxel Agent",
        "status": "initialized",
        "timestamp": time.time(),
        "voxels_processed": 0
    }
    
    with open(state_file, "w") as f:
        json.dump(state, f, indent=2)
        
    print(f"[*] Agent state initialized at {state_file}")
    print("[*] Minetest Voxel Agent running in offline coordination mode.")

if __name__ == "__main__":
    main()
