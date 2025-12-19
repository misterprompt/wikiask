"""
🔬 TEST RAPIDE - Nouvelle Synthèse Vulgarisée
"""

import asyncio
import httpx
import json
import time

API_URL = "http://localhost:8001/api/v6/deep-search"

# 2 questions pour tester la vulgarisation
TEST_QUESTIONS = [
    {"q": "Qu'est-ce que la blockchain ?", "lang": "fr"},
    {"q": "What is quantum physics?", "lang": "en"},
]

async def test_vulgarization():
    print("TEST VULGARISATION - Nouvelle Version")
    print("=" * 70)
    
    results = []
    
    for i, item in enumerate(TEST_QUESTIONS):
        query = item["q"]
        lang = item["lang"]
        
        print(f"\n[Test {i+1}/2] {query}")
        print("-" * 60)
        
        synthesis = ""
        faq = ""
        
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                async with client.stream("GET", API_URL, params={"q": query, "lang": lang}) as response:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            try:
                                event = json.loads(line[6:])
                                event_type = event.get("type", "")
                                event_data = event.get("data", {})
                                
                                if event_type == "synthesis":
                                    synthesis = event_data.get("text", "")
                                elif event_type == "faq":
                                    faq = event_data.get("text", "")
                                elif event_type == "complete":
                                    elapsed = event_data.get("elapsed_ms", 0)
                                    print(f"Termine en {elapsed}ms")
                            except:
                                continue
            
            results.append({
                "question": query,
                "synthesis": synthesis,
                "faq": faq
            })
            
        except Exception as e:
            print(f"Erreur: {e}")
        
        await asyncio.sleep(2)
    
    # Sauvegarder les resultats
    with open("vulgarization_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print("\nResultats sauvegardes dans vulgarization_results.json")

if __name__ == "__main__":
    asyncio.run(test_vulgarization())
