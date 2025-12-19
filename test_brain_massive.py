# -*- coding: utf-8 -*-
"""
🧪 MEGA TEST SUITE - Cerveau WikiAsk
=====================================
Tests massifs avec les 82 APIs gratuites
"""

import asyncio
import httpx
import time
import json
from datetime import datetime

API_URL = "https://universal-api-hub.fly.dev"

# Tests par catégorie
TEST_QUERIES = {
    "finance": [
        "prix bitcoin aujourd'hui",
        "cours ethereum euro",
        "taux change dollar euro",
        "bourse CAC40 aujourd'hui",
        "crypto solana prix",
    ],
    "news": [
        "actualités france aujourd'hui",
        "news intelligence artificielle",
        "dernières nouvelles tech",
        "actualités sport",
        "breaking news monde",
    ],
    "science": [
        "dernières découvertes NASA",
        "recherche cancer 2024",
        "articles scientifiques IA",
        "tremblements de terre récents",
        "nouvelles spatiales",
    ],
    "weather": [
        "météo Paris demain",
        "température New York",
        "prévisions météo Lyon",
        "qualité air Paris",
    ],
    "entertainment": [
        "meilleurs films 2024",
        "séries Netflix populaires",
        "nouveaux jeux vidéo",
        "anime populaires",
        "musique tendance",
    ],
    "food": [
        "recette pizza maison",
        "cocktail mojito",
        "plats végétariens faciles",
        "brasseries Paris",
    ],
    "knowledge": [
        "qu'est-ce que le machine learning",
        "histoire de la France",
        "définition blockchain",
        "biographie Einstein",
        "prix Nobel 2024",
    ],
    "tech": [
        "GitHub trending repos",
        "Python packages populaires",
        "stack overflow questions",
        "npm packages tendance",
    ],
    "sports": [
        "résultats foot Ligue 1",
        "classement NBA",
        "tennis ATP classement",
    ],
    "education": [
        "universités France classement",
        "quiz culture générale",
        "apprendre programmation",
    ],
}

async def test_brain_query(client: httpx.AsyncClient, query: str) -> dict:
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
                "success": True,
                "duration": round(duration, 2),
                "apis_called": data.get("apis_called", 0),
                "apis_successful": data.get("apis_successful", 0),
                "results_count": len(data.get("results", [])),
            }
        else:
            return {
                "query": query,
                "success": False,
                "error": f"HTTP {resp.status_code}",
                "duration": round(duration, 2)
            }
    except Exception as e:
        return {
            "query": query,
            "success": False,
            "error": str(e),
            "duration": round(time.time() - start, 2)
        }

async def test_search(client: httpx.AsyncClient, query: str, mode: str = "speed") -> dict:
    """Teste une recherche complète."""
    start = time.time()
    try:
        resp = await client.get(
            f"{API_URL}/api/v6/search",
            params={"q": query, "lang": "fr", "mode": mode},
            timeout=30.0
        )
        duration = time.time() - start
        
        if resp.status_code == 200:
            data = resp.json()
            return {
                "query": query,
                "mode": mode,
                "success": True,
                "duration": round(duration, 2),
                "has_synthesis": bool(data.get("synthesis")),
                "links_count": len(data.get("links", [])),
            }
        else:
            return {
                "query": query,
                "mode": mode,
                "success": False,
                "error": f"HTTP {resp.status_code}",
                "duration": round(duration, 2)
            }
    except Exception as e:
        return {
            "query": query,
            "mode": mode,
            "success": False,
            "error": str(e),
            "duration": round(time.time() - start, 2)
        }

async def run_all_tests():
    """Lance tous les tests."""
    print("=" * 60)
    print("🧪 MEGA TEST SUITE - WikiAsk Cerveau 82 APIs")
    print("=" * 60)
    print(f"Démarré: {datetime.now().isoformat()}")
    print()
    
    async with httpx.AsyncClient() as client:
        all_results = []
        
        # Test 1: Brain Stats
        print("📊 Test Brain Stats...")
        resp = await client.get(f"{API_URL}/api/brain/stats")
        stats = resp.json()
        print(f"   Total APIs: {stats['total_apis']}")
        print(f"   Catégories: {list(stats['categories'].keys())}")
        print()
        
        # Test 2: Cache Stats
        print("💾 Test Cache Stats...")
        resp = await client.get(f"{API_URL}/api/cache/stats")
        cache = resp.json()
        print(f"   Search Cache: {cache['search_cache']}")
        print()
        
        # Test 3: Tests par catégorie
        for category, queries in TEST_QUERIES.items():
            print(f"🔬 Test Catégorie: {category.upper()}")
            
            for query in queries[:2]:  # 2 queries par catégorie pour aller vite
                result = await test_brain_query(client, query)
                all_results.append(result)
                
                status = "✅" if result["success"] else "❌"
                apis = result.get("apis_successful", 0)
                print(f"   {status} '{query[:40]}' - {result['duration']}s - {apis} APIs")
            print()
        
        # Test 4: Recherche complète
        print("🔍 Tests Recherche Complète (mode speed)...")
        search_queries = [
            "bitcoin prix",
            "intelligence artificielle",
            "recette facile",
            "météo Paris",
        ]
        
        for query in search_queries:
            result = await test_search(client, query, "speed")
            all_results.append(result)
            
            status = "✅" if result["success"] else "❌"
            synth = "📝" if result.get("has_synthesis") else "⚠️"
            print(f"   {status} '{query}' - {result['duration']}s - {synth} {result.get('links_count', 0)} liens")
        print()
        
        # Résumé
        print("=" * 60)
        print("📊 RÉSUMÉ")
        print("=" * 60)
        
        successful = [r for r in all_results if r.get("success")]
        failed = [r for r in all_results if not r.get("success")]
        
        print(f"✅ Succès: {len(successful)}/{len(all_results)}")
        print(f"❌ Échecs: {len(failed)}/{len(all_results)}")
        
        if successful:
            avg_time = sum(r["duration"] for r in successful) / len(successful)
            print(f"⏱️ Temps moyen: {round(avg_time, 2)}s")
        
        if failed:
            print("\n❌ Requêtes échouées:")
            for r in failed:
                print(f"   - {r['query']}: {r.get('error', 'Unknown')}")
        
        print()
        print(f"Terminé: {datetime.now().isoformat()}")
        
        return all_results

if __name__ == "__main__":
    results = asyncio.run(run_all_tests())
    
    # Sauvegarder les résultats
    with open("test_results_brain.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n💾 Résultats sauvegardés dans test_results_brain.json")
