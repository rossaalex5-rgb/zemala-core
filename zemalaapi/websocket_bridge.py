import asyncio, websockets, subprocess, json, os, shlex
from datetime import datetime

LOGFILE = os.path.expanduser("~/zemalaapi/ws_log.jsonl")
TOKEN = "ZEMALACORESTUFE100"
REGISTRY_FILE = os.path.expanduser("~/zemala_core/registry/commands.json")

def log(e):
    os.makedirs(os.path.dirname(LOGFILE), exist_ok=True)
    with open(LOGFILE, "a") as f:
        f.write(json.dumps({"ts": datetime.utcnow().isoformat(), "event": e}) + "\n")

def load_registry():
    try:
        with open(REGISTRY_FILE) as f:
            data = json.load(f)
            return {c["name"]: c for c in data.get("commands", [])}
    except:
        return {}

REGISTRY = load_registry()

def is_allowed(cmd, args):
    entry = REGISTRY.get(cmd)
    if not entry:
        return False, "not-registered"

    if entry["type"] == "script":
        if not args:
            return False, "missing-script"
        script = os.path.abspath(os.path.expanduser(args[0]))
        allowed = os.path.abspath(os.path.expanduser(entry.get("allowed_dir","")))
        if not script.startswith(allowed + os.sep):
            return False, "out-of-scope"

    return True, None

async def handler(ws):
    async for msg in ws:
        try:
            data = json.loads(msg)

            if data.get("token") != TOKEN:
                await ws.send(json.dumps({"error":"unauthorized"}))
                continue

            if data.get("type") != "command":
                await ws.send(json.dumps({"error":"bad-schema"}))
                continue

            cmd_raw = data.get("command","")
            parts = shlex.split(cmd_raw)
            if not parts:
                await ws.send(json.dumps({"error":"empty"}))
                continue

            cmd = os.path.basename(parts[0])
            args = parts[1:]

            ok, reason = is_allowed(cmd, args)
            if not ok:
                await ws.send(json.dumps({"error":"forbidden","reason":reason}))
                continue

            proc = subprocess.run([parts[0]] + args, capture_output=True, text=True)

            resp = {
                "stdout": proc.stdout,
                "stderr": proc.stderr,
                "code": proc.returncode
            }

            log({"in": data, "out": resp})
            await ws.send(json.dumps(resp))

        except Exception as e:
            await ws.send(json.dumps({"error": str(e)}))


async def main():
    print("WS running on 127.0.0.1:3471")
    async with websockets.serve(handler, "127.0.0.1", 3471):
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
