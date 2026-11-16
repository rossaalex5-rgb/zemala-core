import time
import os
import subprocess

LEDGER_FILE = "clean_ledger.jsonl"
BRIDGE_SCRIPT = "zemala_voxel_3d.py"
POLL_INTERVAL = 3.47

def get_ledger_mtime():
    if os.path.exists(LEDGER_FILE):
        return os.path.getmtime(LEDGER_FILE)
    return 0

def main():
    print("🚀 3D Voxel Watch Loop started. Monitoring ledger changes...")
    last_mtime = get_ledger_mtime()
    
    # Initial generation
    subprocess.run(["python3", BRIDGE_SCRIPT], check=False)

    while True:
        current_mtime = get_ledger_mtime()
        if current_mtime != last_mtime:
            print(f"🔄 Ledger update detected at {time.strftime('%Y-%m-%d %H:%M:%S')}. Regenerating 3D voxel visualization...")
            subprocess.run(["python3", BRIDGE_SCRIPT], check=False)
            last_mtime = current_mtime
            
        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    main()
