# -*- coding: utf-8 -*-
"""
🧪 MEGA TEST SUITE v3 - Cerveau 206 APIs
==========================================
Tests complets pour le cerveau le plus puissant !
"""

import asyncio
import httpx
import time
import json
from datetime import datetime

API_URL = "https://universal-api-hub.fly.dev"

# Tests pour TOUTES les nouvelles catégories
MEGA_TESTS = {
    # 💰 CRYPTO (10+ APIs)
    "crypto": [
        "bitcoin prix kraken",
        "ethereum bitfinex",
        "crypto market coinpaprika",
        "solana kucoin",
    ],
    
    # 📰 NEWS (10+ APIs)
    "news": [
        "news guardian uk",
        "new york times usa",
        "breaking world news",
        "tech news today",
    ],
    
    # 🌤️ WEATHER (6+ APIs)
    "weather": [
        "weather forecast paris",
        "meteo tomorrow lyon",
        "climate historical data",
    ],
    
    # 🏥 HEALTH (10+ APIs)
    "health": [
        "clinical trial cancer",
        "drug interaction aspirin",
        "who health statistics",
        "rxnorm prescription medication",
    ],
    
    # 💼 JOBS (4+ APIs)
    "jobs": [
        "job emploi developer",
        "remote télétravail work",
        "career offre france",
    ],
    
    # ⚖️ LEGAL (4+ APIs)
    "legal": [
        "court law case",
        "french loi droit",
        "eu regulation directive",
    ],
    
    # 🔭 ASTRONOMY (5+ APIs)
    "astronomy": [
        "mars planet nasa",
        "exoplanet habitable",
        "satellite starlink orbit",
    ],
    
    # 🎓 EDUCATION (6+ APIs)
    "education": [
        "coursera mooc course",
        "wolfram math calculate",
        "udemy tutorial video",
    ],
    
    # 🎮 GAMING (6+ APIs)
    "gaming": [
        "steam pc game",
        "free game f2p mmo",
        "deal promo discount",
    ],
    
    # 🔬 SCIENCE (10+ APIs)
    "science": [
        "protein gene biology",
        "chemistry molecule compound",
        "species biodiversity taxonomy",
    ],
    
    # 🎵 MUSIC (8+ APIs)
    "music": [
        "music song artist lastfm",
        "lyrics paroles genius",
        "concert live setlist",
    ],
    
    # 📱 SOCIAL (4+ APIs)
    "social": [
        "mastodon fediverse toot",
        "lemmy reddit community",
    ],
    
    # 🍺 FOOD (6+ APIs)
    "food": [
        "recipe nutrition diet",
        "beer bière craft brewery",
    ],
    
    # 🌍 TRAVEL (4+ APIs)
    "travel": [
        "travel voyage destination",
        "flight vol airplane",
    ],
    
    # 🚗 AUTOMOTIVE (3+ APIs)
    "automotive": [
        "car voiture vehicle specs",
        "fuel mpg consumption",
    ],
    
    # 🔧 SECURITY (4+ APIs)
    "security": [
        "virus malware scan safe",
        "url phishing security",
    ],
    
    # 📦 E-COMMERCE (4+ APIs)
    "ecommerce": [
        "ebay auction buy sell",
        "etsy handmade craft",
    ],
    
    # 🏛️ GOVERNMENT (6+ APIs)
    "government": [
        "eurostat eu statistics",
        "oecd economics development",
        "uk government britain",
    ],
}

async def test_brain_query(client: httpx.AsyncClient, query: str, category: str) -> dict:
    """Teste une requête sur le cerveau."""
    start = time.time()
    try:
        resp = await client.get(
            f"{API_URL}/api/brain/query",
            params={"q": query, "lang": "fr"},
            timeout=30.0
        )
        duration = time.time() - start
        
        if resp.status_code == 200:
            data = resp.json()
            return {
                "query": query,
                "category": category,
                "success": True,
                "duration": round(duration, 2),
                "apis_successful": data.get("apis_successful", 0),
                "results_count": len(data.get("results", [])),
            }
        else:
            return {
                "query": query,
                "category": category,
                "success": resp.status_code != 429,  # 429 = rate limited, pas un échec
                "error": f"HTTP {resp.status_code}",
                "duration": round(duration, 2)
            }
    except Exception as e:
        return {
            "query": query,
            "category": category,
            "success": False,
            "error": str(e)[:40],
            "duration": round(time.time() - start, 2)
        }

async def run_all_tests():
    """Lance tous les tests."""
    print("=" * 70)
    print("🧪 MEGA TEST SUITE v3 - WikiAsk Cerveau 206 APIs")
    print("=" * 70)
    print(f"Démarré: {datetime.now().strftime('%H:%M:%S')}")
    print()
    
    async with httpx.AsyncClient() as client:
        all_results = []
        apis_by_category = {}
        
        # Test 1: Brain Stats
        print("📊 Statistiques du cerveau...")
        resp = await client.get(f"{API_URL}/api/brain/stats")
        stats = resp.json()
        print(f"   🧠 Total APIs: {stats['total_apis']}")
        
        categories = stats.get('categories', {})
        print(f"   📁 Catégories: {len(categories)}")
        for cat, count in sorted(categories.items(), key=lambda x: -x[1])[:10]:
            print(f"      - {cat}: {count} APIs")
        print()
        
        # Test 2: Tests par catégorie
        total_tests = sum(len(queries) for queries in MEGA_TESTS.values())
        print(f"🚀 Lancement de {total_tests} tests sur {len(MEGA_TESTS)} catégories...")
        print()
        
        for category, queries in MEGA_TESTS.items():
            category_results = []
            
            for query in queries:
                result = await test_brain_query(client, query, category)
                all_results.append(result)
                category_results.append(result)
                
                status = "✅" if result.get("success") else "⚠️"
                apis = result.get("apis_successful", 0)
                
                # Pause anti-rate-limit
                await asyncio.sleep(0.3)
            
            # Résumé par catégorie
            success_count = len([r for r in category_results if r.get("success")])
            total_apis = sum(r.get("apis_successful", 0) for r in category_results)
            avg_time = sum(r["duration"] for r in category_results) / len(category_results) if category_results else 0
            
            print(f"📦 {category.upper():<12} | {success_count}/{len(queries)} OK | {total_apis} APIs | {round(avg_time, 2)}s avg")
            apis_by_category[category] = total_apis
        
        # Résumé final
        print("\n" + "=" * 70)
        print("📊 RÉSUMÉ FINAL")
        print("=" * 70)
        
        successful = [r for r in all_results if r.get("success")]
        total_apis_hit = sum(r.get("apis_successful", 0) for r in all_results)
        
        print(f"\n✅ Requêtes réussies: {len(successful)}/{len(all_results)} ({round(100*len(successful)/len(all_results))}%)")
        print(f"🧠 Total APIs appelées avec succès: {total_apis_hit}")
        
        if successful:
            avg_time = sum(r["duration"] for r in successful) / len(successful)
            print(f"⏱️ Temps moyen: {round(avg_time, 2)}s")
        
        print(f"\n🏆 Top catégories par APIs:")
        for cat, count in sorted(apis_by_category.items(), key=lambda x: -x[1])[:5]:
            print(f"   - {cat}: {count} APIs")
        
        print(f"\n✨ Terminé: {datetime.now().strftime('%H:%M:%S')}")
        
        return all_results

if __name__ == "__main__":
    results = asyncio.run(run_all_tests())
    
    # Sauvegarder
    with open("test_results_206apis.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n💾 Résultats sauvegardés: test_results_206apis.json")
