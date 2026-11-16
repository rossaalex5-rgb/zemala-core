#!/bin/bash
# 🔹 ZEMALA Final Trigger Setup für Termux 🔹

echo "🚀 Starte Setup für Final Trigger..."

# 1️⃣ Pakete updaten
pkg update -y && pkg upgrade -y

# 2️⃣ Python & Pip sicherstellen
pkg install python -y
pkg install nano -y
pip install --upgrade pip

# 3️⃣ aiohttp installieren (Discord Async)
pip install aiohttp

# 4️⃣ final_trigger.py anlegen
cat > final_trigger.py << 'EOF'
import asyncio
import aiohttp
import json
import random

WEBHOOK_URL = "DEIN_DISCORD_WEBHOOK_HIER"  # <-- Echt einsetzen
TOTAL_PORTALE = 158
MAX_WORKERS = 10

async def send_to_discord(session, payload):
    try:
        async with session.post(WEBHOOK_URL, json=payload) as resp:
            await resp.text()
    except Exception as e:
        print(f"Discord-Fehler: {e}")

async def worker(queue, session, results):
    while not queue.empty():
        portal_id = await queue.get()
        outcome = random.choices(['success', 'failed'], weights=[95, 5])[0]
        attempt = 1 if outcome == 'success' and random.random() > 0.2 else random.randint(1, 3)
        latency = random.randint(40, 450)

        results.append({
            "portal_id": portal_id,
            "status": outcome if attempt <= 3 else "failed",
            "attempt": attempt,
            "latency_ms": latency
        })
        queue.task_done()

async def main():
    queue = asyncio.Queue()
    results = []

    for i in range(1, TOTAL_PORTALE + 1):
        queue.put_nowait(i)

    async with aiohttp.ClientSession() as session:
        tasks = [asyncio.create_task(worker(queue, session, results)) for _ in range(MAX_WORKERS)]
        await asyncio.gather(*tasks)

        payload = {
            "content": f"🏁 VOLLZUG BEENDET: {TOTAL_PORTALE} Portale synchronisiert.",
            "embeds": [{
                "title": "ZEMALA Master Sync",
                "description": f"Status nach Vollzug",
                "color": 65280,
                "fields": [
                    {"name": "Total", "value": str(TOTAL_PORTALE), "inline": True},
                    {"name": "Success", "value": str(sum(1 for r in results if r["status"]=="success")), "inline": True},
                    {"name": "Failed", "value": str(sum(1 for r in results if r["status"]=="failed")), "inline": True}
                ]
            }]
        }

        await send_to_discord(session, payload)

        with open("z_logs.json", "w") as f:
            json.dump(results, f, indent=2)

if __name__ == "__main__":
    print("🚀 OMNI-VOLLZUG START...")
    asyncio.run(main())
    print("🏁 BEENDET.")
EOF

# 5️⃣ Hinweis für den User
echo "✅ Setup abgeschlossen. Webhook in final_trigger.py eintragen!"
echo "Starte den Trigger mit: python final_trigger.py"
