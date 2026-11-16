import json
import os
import hashlib

LEDGER_PATH = "core/ledger.jsonl"
PERMISSIONS_PATH = "core/permissions.json"

def audit_chain():
    if not os.path.exists(LEDGER_PATH):
        print("[AUDIT ERROR] Ledger file not found!")
        return False

    expected_prev_hash = None
    block_count = 0
    
    print("=" * 60)
    print(" ZEMALA SSoT // ZERO-TOLERANCE HARD-FAIL AUDITOR")
    print("=" * 60)

    with open(LEDGER_PATH, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, start=1):
            if not line.strip():
                continue
            try:
                block = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"[FAIL] Line {idx}: Invalid JSON -> {e}")
                return False

            stored_seal = block.pop("sha256_seal", None)
            seq = block.get("block_sequence") or block.get("sequence") or idx
            node_id = block.get("node_id", "unknown_node")
            current_prev_hash = block.get("prev_hash")

            if not stored_seal:
                print(f"[FAIL] Block #{seq}: Missing SHA-256 seal!")
                return False

            if idx == 1:
                expected_prev_hash = current_prev_hash

            if current_prev_hash != expected_prev_hash:
                print(f"[FAIL] Block #{seq}: Chain broken! Expected prev_hash {str(expected_prev_hash)[:12]}..., got {str(current_prev_hash)[:12]}...")
                return False

            # Strict hash calculation
            block_string = json.dumps(block, sort_keys=True, separators=(',', ':'))
            calculated_seal = hashlib.sha256(block_string.encode("utf-8")).hexdigest()

            if calculated_seal != stored_seal:
                print(f"[FAIL] Block #{seq} ({node_id}): CRITICAL HASH MISMATCH! Integrity violation detected.")
                print(f"       Stored:     {stored_seal}")
                print(f"       Calculated: {calculated_seal}")
                return False
            else:
                print(f"[PASS] Block #{seq} ({node_id}) -> Seal verified: {stored_seal[:16]}...")
            
            expected_prev_hash = stored_seal
            block_count += 1

    print("=" * 60)
    print(f" AUDIT BESTANDEN: {block_count} Blöcke kryptografisch intakt.")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = audit_chain()
    if not success:
        exit(1)
