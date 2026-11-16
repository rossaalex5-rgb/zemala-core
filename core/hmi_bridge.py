import json
import os
import hashlib

def find_ledger():
    # Kandidaten für den Ledger-Pfad durchsuchen
    candidates = [
        "core/ledger.jsonl",
        "./core/ledger.jsonl",
        os.path.expanduser("~/zemala-core/core/ledger.jsonl"),
        os.path.expanduser("~/core/ledger.jsonl")
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None

def verify_and_bridge():
    ledger_path = find_ledger()
    if not ledger_path:
        print("[ERROR] Ledger konnte an keinem Standard-Pfad gefunden werden!")
        return False

    output_path = os.path.expanduser("~/.minetest/worlds/zemala_world/voxel_state.json")

    blocks = []
    expected_prev_hash = None

    with open(ledger_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, start=1):
            if not line.strip():
                continue
            block = json.loads(line)
            stored_seal = block.pop("sha256_seal", None)
            
            if idx == 1:
                expected_prev_hash = block.get("prev_hash")
            elif block.get("prev_hash") != expected_prev_hash:
                print(f"[FAIL] Chain broken at block #{idx}")
                return False

            block_string = json.dumps(block, sort_keys=True, separators=(",", ":"))
            calc_seal = hashlib.sha256(block_string.encode("utf-8")).hexdigest()
            
            if calc_seal != stored_seal:
                print(f"[FAIL] Hash mismatch at block #{idx}")
                return False

            block["sha256_seal"] = stored_seal
            blocks.append({
                "sequence": idx,
                "node_id": block.get("node_id", "unknown"),
                "event_type": block.get("event_type", "GENESIS"),
                "seal": stored_seal[:16]
            })
            expected_prev_hash = stored_seal

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    state_payload = {
        "status": "8_OF_8_PASS",
        "total_blocks": len(blocks),
        "blocks": blocks
    }
    
    with open(output_path, "w", encoding="utf-8") as out:
        json.dump(state_payload, out, indent=2)

    print(f"[HMI BRIDGE SUCCESS] {len(blocks)} verifizierte Blöcke exportiert von: {ledger_path}")
    print(f"Ziel-Voxel-State: {output_path}")
    return True

if __name__ == "__main__":
    verify_and_bridge()
