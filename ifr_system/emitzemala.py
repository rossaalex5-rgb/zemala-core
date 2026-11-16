import os, json, uuid, sys
from datetime import datetime

INBOX = os.path.expanduser("~/zemala-core/vault/inbox")

def main():
    try:
        raw = sys.stdin.read().strip()
        obj = json.loads(raw)
        event = {
            "id": str(uuid.uuid4()),
            "source": "ifr_system",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "payload": obj
        }
        path = os.path.join(INBOX, f"zemala-ingress-{event['id']}.json")
        with open(path, "w") as f:
            json.dump(event, f, ensure_ascii=False)
        print(f"SUCCESS: {path}")
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)

if __name__ == "__main__": main()
