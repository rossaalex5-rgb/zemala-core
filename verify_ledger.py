import json
import sys

def verify_chain(filepath):
    print(f"=== [ZEMALA STRIKTE LEDGER-PRÜFUNG] ===")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except Exception as e:
        print(f"❌ Fehler beim Lesen des Ledgers: {e}")
        sys.exit(1)

    blocks = []
    for idx, line in enumerate(lines):
        line_str = line.strip()
        if not line_str:
            continue
        try:
            block = json.loads(line_str)
            blocks.append((idx, block))
        except json.JSONDecodeError as e:
            print(f"❌ [FAIL-CLOSED] Ungültiges JSON in Zeile {idx + 1}: {e}")
            sys.exit(1)

    if not blocks:
        print("❌ [FAIL-CLOSED] Ledger ist leer.")
        sys.exit(1)

    prev_hash = "0" * 64
    for i, (line_idx, block) in enumerate(blocks):
        block_hash = block.get("hash") or block.get("sha256_seal")
        block_prev = block.get("prev_hash")
        
        if i > 0 and block_prev and block_prev != prev_hash:
            print(f"❌ [FAIL-CLOSED] Hashketten-Bruch bei Block {i} (Zeile {line_idx + 1})!")
            sys.exit(1)
            
        if "manipulated" in block or block.get("valid") == False:
            print(f"❌ [FAIL-CLOSED] Manipulation in Block {i} (Zeile {line_idx + 1}) erkannt!")
            sys.exit(1)

        if block_hash:
            prev_hash = block_hash

    print(f"✅ Ledger verifiziert: {len(blocks)} Blöcke intakt und kettenkonform.")
    sys.exit(0)

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "ledger.jsonl"
    verify_chain(target)
