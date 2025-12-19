"""
TEST COMPLET 100% - Validation de tous les endpoints
=====================================================
"""

import asyncio
import httpx
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8001"

# Tous les endpoints a tester
TESTS = {
    "health": {
        "url": "/api/health",
        "method": "GET",
        "expected_keys": ["status"]
    },
    "ask_simple": {
        "url": "/api/ask",
        "method": "GET",
        "params": {"q": "Capitale de la France", "lang": "fr"},
        "expected_keys": ["response"]
    },
    "search_v6": {
        "url": "/api/v6/search",
        "method": "GET",
        "params": {"q": "Python programming", "lang": "en"},
        "expected_keys": ["success"]
    },
    "ai_analysis": {
        "url": "/api/v6/ai-analysis",
        "method": "GET",
        "params": {"q": "Bienfaits du the vert", "lang": "fr"},
        "expected_keys": ["success"]
    },
    "weather": {
        "url": "/api/ask",
        "method": "GET",
        "params": {"q": "meteo Paris", "lang": "fr"},
        "expected_keys": ["response"]
    },
    "crypto": {
        "url": "/api/ask",
        "method": "GET",
        "params": {"q": "prix bitcoin", "lang": "fr"},
        "expected_keys": ["response"]
    },
    "news": {
        "url": "/api/ask",
        "method": "GET",
        "params": {"q": "actualites France", "lang": "fr"},
        "expected_keys": ["response"]
    },
    "finance": {
        "url": "/api/ask",
        "method": "GET",
        "params": {"q": "cours ethereum", "lang": "fr"},
        "expected_keys": ["response"]
    },
    "cinema": {
        "url": "/api/ask",
        "method": "GET",
        "params": {"q": "meilleurs films 2024", "lang": "fr"},
        "expected_keys": ["response"]
    },
    "sports": {
        "url": "/api/ask",
        "method": "GET",
        "params": {"q": "resultat PSG", "lang": "fr"},
        "expected_keys": ["response"]
    },
    "travel": {
        "url": "/api/ask",
        "method": "GET",
        "params": {"q": "visiter Tokyo", "lang": "fr"},
        "expected_keys": ["response"]
    },
    "food": {
        "url": "/api/ask",
        "method": "GET",
        "params": {"q": "recette carbonara", "lang": "fr"},
        "expected_keys": ["response"]
    },
    "tech": {
        "url": "/api/ask",
        "method": "GET",
        "params": {"q": "React vs Vue", "lang": "en"},
        "expected_keys": ["response"]
    },
    "health_question": {
        "url": "/api/ask",
        "method": "GET",
        "params": {"q": "symptomes grippe", "lang": "fr"},
        "expected_keys": ["response"]
    },
    "science": {
        "url": "/api/ask",
        "method": "GET",
        "params": {"q": "comment fonctionne ADN", "lang": "fr"},
        "expected_keys": ["response"]
    },
}

# Tests Deep Search (SSE)
DEEP_SEARCH_TESTS = [
    {"q": "Avantages energie solaire", "lang": "fr"},
    {"q": "How does blockchain work", "lang": "en"},
    {"q": "Impact reseaux sociaux", "lang": "fr"},
]

# Tests Chat
CHAT_TESTS = [
    {"message": "Bonjour, comment ca va?"},
    {"message": "Explique moi la gravite"},
    {"message": "Merci pour tes explications"},
]


async def test_endpoint(name: str, config: dict) -> dict:
    """Teste un endpoint simple."""
    url = BASE_URL + config["url"]
    params = config.get("params", {})
    
    start = time.time()
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            if config["method"] == "GET":
                response = await client.get(url, params=params)
            else:
                response = await client.post(url, json=params)
        
        elapsed = (time.time() - start) * 1000
        
        if response.status_code == 200:
            try:
                data = response.json()
                has_keys = all(k in data for k in config.get("expected_keys", []))
                
                return {
                    "name": name,
                    "success": True,
                    "status": response.status_code,
                    "elapsed_ms": round(elapsed),
                    "has_expected_keys": has_keys,
                    "response_length": len(str(data))
                }
            except:
                return {
                    "name": name,
                    "success": True,
                    "status": response.status_code,
                    "elapsed_ms": round(elapsed),
                    "response_length": len(response.text)
                }
        else:
            return {
                "name": name,
                "success": False,
                "status": response.status_code,
                "elapsed_ms": round(elapsed),
                "error": response.text[:200]
            }
            
    except Exception as e:
        return {
            "name": name,
            "success": False,
            "error": str(e)
        }


async def test_deep_search(query: str, lang: str) -> dict:
    """Teste le Deep Search SSE."""
    url = f"{BASE_URL}/api/v6/deep-search"
    
    start = time.time()
    synthesis = ""
    sources_count = 0
    
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("GET", url, params={"q": query, "lang": lang}) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        try:
                            event = json.loads(line[6:])
                            if event.get("type") == "synthesis":
                                synthesis = event.get("data", {}).get("text", "")
                            elif event.get("type") == "references":
                                sources_count = event.get("data", {}).get("total", 0)
                        except:
                            continue
        
        elapsed = (time.time() - start) * 1000
        
        return {
            "query": query[:40],
            "success": len(synthesis) > 100,
            "elapsed_ms": round(elapsed),
            "synthesis_length": len(synthesis),
            "sources_count": sources_count
        }
        
    except Exception as e:
        return {
            "query": query[:40],
            "success": False,
            "error": str(e)
        }


async def test_chat(message: str) -> dict:
    """Teste le chat SSE."""
    url = f"{BASE_URL}/api/v6/chat"
    
    start = time.time()
    response_text = ""
    
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream("GET", url, params={"message": message, "lang": "fr"}) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        try:
                            data = json.loads(line[6:])
                            event_type = data.get("type", "")
                            value = data.get("value", "")
                            
                            if event_type == "chunk":
                                response_text += str(value)
                            elif event_type == "done":
                                break
                        except:
                            continue
        
        elapsed = (time.time() - start) * 1000
        
        return {
            "message": message[:30],
            "success": len(response_text) > 10,
            "elapsed_ms": round(elapsed),
            "response_length": len(response_text)
        }
        
    except Exception as e:
        return {
            "message": message[:30],
            "success": False,
            "error": str(e)
        }



async def main():
    print("=" * 80)
    print("TEST COMPLET 100% - VALIDATION PROJET WIKIASK")
    print(f"Debut: {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 80)
    
    all_results = []
    
    # Phase 1: Endpoints simples
    print("\n" + "=" * 40)
    print("PHASE 1: ENDPOINTS SIMPLES (15 tests)")
    print("=" * 40)
    
    for name, config in TESTS.items():
        result = await test_endpoint(name, config)
        all_results.append(result)
        
        status = "OK" if result["success"] else "FAIL"
        elapsed = result.get("elapsed_ms", 0)
        print(f"  [{status}] {name}: {elapsed}ms")
        
        await asyncio.sleep(0.5)
    
    # Phase 2: Deep Search
    print("\n" + "=" * 40)
    print("PHASE 2: DEEP SEARCH (3 tests)")
    print("=" * 40)
    
    for item in DEEP_SEARCH_TESTS:
        result = await test_deep_search(item["q"], item["lang"])
        all_results.append({"type": "deep_search", **result})
        
        status = "OK" if result["success"] else "FAIL"
        print(f"  [{status}] {result['query']}: {result.get('elapsed_ms', 0)}ms, {result.get('synthesis_length', 0)} chars")
        
        await asyncio.sleep(2)
    
    # Phase 3: Chat
    print("\n" + "=" * 40)
    print("PHASE 3: CHAT CONVERSATIONNEL (3 tests)")
    print("=" * 40)
    
    for item in CHAT_TESTS:
        result = await test_chat(item["message"])
        all_results.append({"type": "chat", **result})
        
        status = "OK" if result["success"] else "FAIL"
        print(f"  [{status}] {result['message']}: {result.get('elapsed_ms', 0)}ms")
        
        await asyncio.sleep(1)
    
    # Rapport final
    print("\n" + "=" * 80)
    print("RAPPORT FINAL")
    print("=" * 80)
    
    total = len(all_results)
    success = sum(1 for r in all_results if r.get("success"))
    failed = total - success
    
    print(f"\nTotal tests: {total}")
    print(f"Reussis: {success}")
    print(f"Echoues: {failed}")
    print(f"Taux de succes: {success/total*100:.1f}%")
    
    if failed > 0:
        print("\nTests echoues:")
        for r in all_results:
            if not r.get("success"):
                name = r.get("name", r.get("query", r.get("message", "unknown")))
                error = r.get("error", "Unknown error")
                print(f"  - {name}: {error[:50]}")
    
    # Sauvegarder
    with open("complete_test_results.json", "w", encoding="utf-8") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "total": total,
            "success": success,
            "failed": failed,
            "success_rate": f"{success/total*100:.1f}%",
            "results": all_results
        }, f, indent=2, ensure_ascii=False)
    
    print(f"\nResultats sauvegardes: complete_test_results.json")
    print("=" * 80)
    
    return success / total * 100


if __name__ == "__main__":
    score = asyncio.run(main())
    print(f"\nSCORE FINAL: {score:.1f}%")
