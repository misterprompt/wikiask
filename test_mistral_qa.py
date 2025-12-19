
import asyncio
import httpx
import json
import time

# List of questions to test various categories (aiming for Mistral-heavy categories) and languages
QUESTIONS = [
    {"q": "Pourquoi le ciel est-il bleu ?", "lang": "fr", "category": "Science"},
    {"q": "What are the common symptoms of the flu?", "lang": "en", "category": "Health"},
    {"q": "Qui a écrit 'Les Misérables' ?", "lang": "fr", "category": "Literature"},
    {"q": "Explique la théorie de la relativité simplement.", "lang": "fr", "category": "Science"},
    {"q": "What is the capital of Australia?", "lang": "en", "category": "Geography"},
    {"q": "Wie funktioniert ein Elektromotor?", "lang": "de", "category": "Technology"}, # German
    {"q": "¿Quién pintó la Mona Lisa?", "lang": "es", "category": "Art"}, # Spanish
    {"q": "Raconte l'histoire de la Révolution française en bref.", "lang": "fr", "category": "History"},
    {"q": "What is photosynthesis?", "lang": "en", "category": "Biology"},
    {"q": "Quelle est la distance entre la Terre et la Lune ?", "lang": "fr", "category": "Astronomy"},
    {"q": "E=mc2 expliqué pour un enfant de 10 ans.", "lang": "fr", "category": "Physics"},
    {"q": "Who invented the telephone?", "lang": "en", "category": "History"},
    {"q": "C'est quoi un trou noir ?", "lang": "fr", "category": "Astronomy"},
    {"q": "Quel est le plus grand océan du monde ?", "lang": "fr", "category": "Geography"},
    {"q": "Describe the water cycle.", "lang": "en", "category": "Science"}
]



API_URL = "http://localhost:8001/api/ask"




async def test_question(index, item):
    query = item["q"]
    lang = item["lang"]
    
    print(f"\n[Test {index+1}/15] Asking: '{query}' ({lang})...")
    
    start_time = time.time()
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Referer": "https://wikiask.io/"
        }
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            response = await client.get(API_URL, params={"q": query, "lang": lang}, headers=headers)
            
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                answer = data.get("response", "No response found")
                provider = data.get("ai_provider", "Unknown")
                detected_cat = data.get("detected_categories", [])
                
                print(f"✅ Response ({elapsed:.2f}s) - Provider: {provider}")
                
                return {
                    "question": query,
                    "answer": answer,
                    "provider": provider,
                    "success": True
                }
            else:
                error_msg = f"Error {response.status_code}: {response.text[:200]}"
                print(f"❌ {error_msg}")
                return {"question": query, "success": False, "error": error_msg}
                
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return {"question": query, "success": False, "error": str(e)}

async def main():
    results = []
    print("🚀 Starting Mistral/AI Engine Test (15 Questions)\n")
    
    for i, item in enumerate(QUESTIONS):
        result = await test_question(i, item)
        results.append(result)
        await asyncio.sleep(1) 
        
    print("\n\n" + "="*60)
    print("TEST SUMMARY & ANALYSIS")
    print("="*60)
    
    with open("mistral_test_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
        
    for i, res in enumerate(results):
        print(f"\nQ{i+1}: {res['question']}")
        if res['success']:
            print(f"Success! Provider: {res.get('provider')}")
        else:
            print(f"FAILED: {res.get('error')}")


if __name__ == "__main__":
    asyncio.run(main())
