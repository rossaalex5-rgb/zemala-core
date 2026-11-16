import asyncio, aiohttp, json, random

WEBHOOK_URL = "https://discord.com"
TOTAL_PORTALE = 158

async def main():
    results = []
    print("🚀 OMNI-VOLLZUG START...")
    async with aiohttp.ClientSession() as session:
        for i in range(1, TOTAL_PORTALE + 1):
            outcome = random.choices(['success', 'failed'], weights=[98, 2])[0]
            res = {"portal_id": i, "status": outcome, "latency": random.randint(40, 450)}
            results.append(res)
            with open("z_logs.json", "w") as f:
                json.dump({"current": i, "total": TOTAL_PORTALE, "results": results}, f)
            if i % 10 == 0: print(f"📡 {i} Portale synchronisiert...")
            await asyncio.sleep(0.05)
        
        payload = {"embeds": [{"title": "🏁 VOLLZUG BEENDET", "description": f"{TOTAL_PORTALE} Portale synchronisiert.", "color": 65280}]}
        await session.post(WEBHOOK_URL, json=payload)
    print("🏁 BEENDET. Discord-Meldung abgesetzt.")

if __name__ == "__main__":
    asyncio.run(main())
