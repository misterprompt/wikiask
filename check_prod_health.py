import asyncio
import httpx
import sys

async def check_production():
    print("🕵️ INSPECTION PRODUCTION (Agents Fly & Netlify)")
    print("===============================================")
    
    endpoints = [
        ("API Health", "https://universal-api-hub.fly.dev/api/health"),
        ("API Deep Search V6", "https://universal-api-hub.fly.dev/api/v6/deep-search?q=test"), # Doit être 200 (stream) ou 422
        ("API Trending", "https://universal-api-hub.fly.dev/api/trending/tech"),
        ("Frontend Main", "https://wikiask.io"),
    ]
    
    async with httpx.AsyncClient(timeout=10) as client:
        for name, url in endpoints:
            try:
                print(f"\nTesting {name} ({url})...")
                # Pour deep search, on ne veut pas lire tout le stream, juste voir si ça connecte
                if "deep-search" in url:
                    async with client.stream("GET", url) as resp:
                        status = resp.status_code
                        print(f"   👉 Status: {status}")
                        if status in [200, 422]: # 422 si manque param, 200 si stream
                             print("   ✅ ALIVE")
                        else:
                             print("   ❌ DEAD")
                else:
                    resp = await client.get(url)
                    print(f"   👉 Status: {resp.status_code}")
                    if resp.status_code == 200:
                        print("   ✅ ALIVE")
                    else:
                        print("   ❌ ERROR")
            except Exception as e:
                print(f"   ❌ CRASH: {e}")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(check_production())
