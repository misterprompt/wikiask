# -*- coding: utf-8 -*-
"""
⚡ BENCHMARK VITESSE APIs - Identifier les lentes et doublons
"""

import asyncio
import httpx
import time
import json
from datetime import datetime

API_URL = "https://universal-api-hub.fly.dev"

# Requêtes de test par catégorie
SPEED_TESTS = {
    "crypto": "bitcoin price",
    "news": "breaking news",
    "weather": "paris weather",
    "health": "aspirin drug",
    "finance": "stock market",
    "science": "nasa space",
    "tech": "github python",
    "entertainment": "movie action",
    "food": "pizza recipe",
    "sports": "football score",
    "education": "university course",
    "travel": "flight paris",
    "music": "rock music",
    "jobs": "developer job",
    "legal": "court case",
    "gaming": "video game",
    "social": "reddit community",
    "government": "statistics data",
}

async def benchmark_single_api(client: httpx.AsyncClient, api_id: str, query: str) -> dict:
    """Benchmark une API spécifique."""
    start = time.time()
    try:
        # On utilise un endpoint de test direct si disponible
        resp = await client.get(
            f"{API_URL}/api/brain/query",
            params={"q": query, "lang": "fr"},
            timeout=10.0
        )
        duration = time.time() - start
        
        if resp.status_code == 200:
            return {"success": True, "duration": round(duration, 3)}
        elif resp.status_code == 429:
            return {"success": True, "duration": round(duration, 3), "rate_limited": True}
        else:
            return {"success": False, "error": f"HTTP {resp.status_code}"}
    except asyncio.TimeoutError:
        return {"success": False, "error": "TIMEOUT", "duration": 10.0}
    except Exception as e:
        return {"success": False, "error": str(e)[:30]}

async def run_speed_benchmark():
    """Lance le benchmark de vitesse."""
    print("=" * 70)
    print("⚡ BENCHMARK VITESSE - APIs WikiAsk")
    print("=" * 70)
    print(f"Démarré: {datetime.now().strftime('%H:%M:%S')}")
    print()
    
    async with httpx.AsyncClient() as client:
        results = {}
        
        # Test 1: Stats globales
        print("📊 Récupération des stats...")
        resp = await client.get(f"{API_URL}/api/brain/stats")
        stats = resp.json()
        total_apis = stats['total_apis']
        print(f"   Total APIs: {total_apis}")
        print()
        
        # Test 2: Benchmark par catégorie
        print("⚡ Tests de vitesse par catégorie...")
        print("-" * 60)
        
        for category, query in SPEED_TESTS.items():
            times = []
            
            # 3 tests par catégorie pour moyenne
            for i in range(3):
                result = await benchmark_single_api(client, category, query)
                if result.get("success") and "duration" in result:
                    times.append(result["duration"])
                await asyncio.sleep(0.2)  # Anti rate-limit
            
            if times:
                avg = sum(times) / len(times)
                min_t = min(times)
                max_t = max(times)
                results[category] = {
                    "avg": round(avg, 3),
                    "min": round(min_t, 3),
                    "max": round(max_t, 3),
                    "tests": len(times)
                }
                
                # Status emoji
                if avg < 0.5:
                    emoji = "🟢"
                    status = "RAPIDE"
                elif avg < 1.0:
                    emoji = "🟡"
                    status = "OK"
                elif avg < 2.0:
                    emoji = "🟠"
                    status = "LENT"
                else:
                    emoji = "🔴"
                    status = "TRES LENT"
                
                print(f"{emoji} {category:<15} | avg: {avg:>5.2f}s | min: {min_t:>5.2f}s | max: {max_t:>5.2f}s | {status}")
            else:
                print(f"❌ {category:<15} | ERREUR")
                results[category] = {"error": True}
        
        # Résumé
        print()
        print("=" * 70)
        print("📊 RÉSUMÉ")
        print("=" * 70)
        
        fast = [k for k, v in results.items() if v.get("avg", 99) < 0.5]
        ok = [k for k, v in results.items() if 0.5 <= v.get("avg", 99) < 1.0]
        slow = [k for k, v in results.items() if 1.0 <= v.get("avg", 99) < 2.0]
        very_slow = [k for k, v in results.items() if v.get("avg", 99) >= 2.0]
        
        print(f"🟢 Rapides (<0.5s): {len(fast)} - {', '.join(fast)}")
        print(f"🟡 OK (0.5-1s): {len(ok)} - {', '.join(ok)}")
        print(f"🟠 Lents (1-2s): {len(slow)} - {', '.join(slow)}")
        print(f"🔴 Très lents (>2s): {len(very_slow)} - {', '.join(very_slow)}")
        
        # Moyenne globale
        all_avgs = [v["avg"] for v in results.values() if "avg" in v]
        if all_avgs:
            global_avg = sum(all_avgs) / len(all_avgs)
            print(f"\n⏱️ Moyenne globale: {global_avg:.2f}s")
        
        print(f"\n✨ Terminé: {datetime.now().strftime('%H:%M:%S')}")
        
        return results

if __name__ == "__main__":
    results = asyncio.run(run_speed_benchmark())
    
    with open("api_speed_benchmark.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\n💾 Résultats: api_speed_benchmark.json")
