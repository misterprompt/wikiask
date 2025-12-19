# -*- coding: utf-8 -*-
"""
🧪 MEGA TEST SUITE v2 - Cerveau 123 APIs
==========================================
Tests massifs avec TOUTES les nouvelles APIs
"""

import asyncio
import httpx
import time
import json
from datetime import datetime

API_URL = "https://universal-api-hub.fly.dev"

# Tests pour les NOUVELLES APIs ajoutées
NEW_API_TESTS = {
    # 🆕 CRYPTO AVANCÉ
    "crypto_binance": [
        "binance bitcoin",
        "trading ethereum",
        "crypto usdt volume",
    ],
    
    # 🆕 SOCIAL & REDDIT
    "social": [
        "reddit discussion python",
        "reddit avis chatgpt",
        "community forum ai",
    ],
    
    # 🆕 TECH & DEV
    "tech_new": [
        "dev.to article javascript",
        "huggingface llm model",
        "machine learning transformer",
        "papers with code benchmark",
    ],
    
    # 🆕 SPORTS AVANCÉS
    "sports_new": [
        "formula 1 verstappen",
        "hockey nhl",
        "baseball mlb",
        "ligue champions football",
    ],
    
    # 🆕 FINANCE AVANCÉE
    "finance_advanced": [
        "world bank gdp france",
        "ecb euro taux",
        "inflation fed dollar",
        "data.gouv france",
    ],
    
    # 🆕 IMAGES & MÉDIAS
    "images": [
        "pexels photo nature",
        "giphy gif cat",
        "pixabay wallpaper",
    ],
    
    # 🆕 ESPACE & SCIENCE
    "space_new": [
        "spacex falcon launch",
        "iss space station",
        "nasa asteroid",
    ],
    
    # 🆕 TRANSPORT & IMMOBILIER
    "transport": [
        "vélo bike sharing paris",
        "tesla ev charge station",
        "immobilier prix paris",
    ],
    
    # 🆕 PODCAST & RADIO
    "audio": [
        "podcast tech",
        "radio jazz stream",
    ],
    
    # 🆕 ÉDUCATION
    "education_new": [
        "mit course free",
        "khan academy math",
        "textbook physics",
    ],
    
    # 🆕 CULTURE
    "culture": [
        "jeu de société monopoly",
        "événement concert paris",
        "boardgame catan",
    ],
}

# Tests existants pour vérifier que tout marche encore
EXISTING_API_TESTS = {
    "crypto": ["bitcoin prix", "ethereum euro"],
    "news": ["actualités france", "tech news AI"],
    "weather": ["météo Paris", "température Lyon"],
    "food": ["recette pizza", "cocktail mojito"],
    "entertainment": ["film action 2024", "anime naruto"],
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
            "error": str(e)[:50],
            "duration": round(time.time() - start, 2)
        }

async def run_all_tests():
    """Lance tous les tests."""
    print("=" * 70)
    print("🧪 MEGA TEST SUITE v2 - WikiAsk Cerveau 123 APIs")
    print("=" * 70)
    print(f"Démarré: {datetime.now().isoformat()}")
    print()
    
    async with httpx.AsyncClient() as client:
        all_results = []
        
        # Test 1: Brain Stats
        print("📊 Test Brain Stats...")
        resp = await client.get(f"{API_URL}/api/brain/stats")
        stats = resp.json()
        print(f"   🧠 Total APIs: {stats['total_apis']}")
        categories = list(stats.get('categories', {}).keys())
        print(f"   📁 Catégories: {len(categories)} ({', '.join(categories[:10])}...)")
        print()
        
        # Test 2: NOUVELLES APIs
        print("🆕 === TESTS NOUVELLES APIs ===")
        for category, queries in NEW_API_TESTS.items():
            print(f"\n🔬 {category.upper()}")
            for query in queries[:2]:  # 2 requêtes par catégorie
                result = await test_brain_query(client, query)
                all_results.append({**result, "category": category, "type": "new"})
                
                status = "✅" if result["success"] else "❌"
                apis = result.get("apis_successful", 0)
                print(f"   {status} '{query[:35]:<35}' | {result['duration']:>4}s | {apis} APIs")
                
                # Pause anti-rate-limit
                await asyncio.sleep(0.5)
        
        print("\n\n" + "=" * 70)
        print("✅ === TESTS APIs EXISTANTES (vérif régression) ===")
        for category, queries in EXISTING_API_TESTS.items():
            print(f"\n🔬 {category.upper()}")
            for query in queries:
                result = await test_brain_query(client, query)
                all_results.append({**result, "category": category, "type": "existing"})
                
                status = "✅" if result["success"] else "❌"
                apis = result.get("apis_successful", 0)
                print(f"   {status} '{query[:35]:<35}' | {result['duration']:>4}s | {apis} APIs")
                await asyncio.sleep(0.5)
        
        # Résumé
        print("\n\n" + "=" * 70)
        print("📊 RÉSUMÉ FINAL")
        print("=" * 70)
        
        new_results = [r for r in all_results if r.get("type") == "new"]
        existing_results = [r for r in all_results if r.get("type") == "existing"]
        
        new_success = len([r for r in new_results if r.get("success")])
        existing_success = len([r for r in existing_results if r.get("success")])
        
        print(f"\n🆕 NOUVELLES APIs:")
        print(f"   ✅ Succès: {new_success}/{len(new_results)}")
        if new_results:
            avg = sum(r["duration"] for r in new_results) / len(new_results)
            print(f"   ⏱️ Temps moyen: {round(avg, 2)}s")
        
        print(f"\n✅ APIs EXISTANTES:")
        print(f"   ✅ Succès: {existing_success}/{len(existing_results)}")
        if existing_results:
            avg = sum(r["duration"] for r in existing_results) / len(existing_results)
            print(f"   ⏱️ Temps moyen: {round(avg, 2)}s")
        
        total_success = new_success + existing_success
        total = len(all_results)
        print(f"\n🎯 TOTAL: {total_success}/{total} ({round(100*total_success/total)}%)")
        
        # Liste des échecs
        failed = [r for r in all_results if not r.get("success")]
        if failed:
            print(f"\n❌ Échecs ({len(failed)}):")
            for r in failed[:10]:
                print(f"   - {r['query'][:40]}: {r.get('error', 'Unknown')}")
        
        print(f"\n✨ Terminé: {datetime.now().isoformat()}")
        
        return all_results

if __name__ == "__main__":
    results = asyncio.run(run_all_tests())
    
    # Sauvegarder
    with open("test_results_123apis.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n💾 Résultats sauvegardés: test_results_123apis.json")
