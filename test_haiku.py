"""
🔬 TEST CLAUDE HAIKU - Résultats détaillés
"""

import asyncio
import httpx
import json
import time

BASE_URL = "http://localhost:8001"

async def test_single():
    print("🔬 TEST CLAUDE HAIKU")
    print("=" * 60)
    
    conv_id = f"test_haiku_{int(time.time())}"
    
    questions = [
        "Météo Tel Aviv",
        "Comment m'habiller ?",
        "Et demain ?"
    ]
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        for q in questions:
            print(f"\n❓ {q}")
            start = time.time()
            response_text = ""
            model = ""
            
            try:
                async with client.stream("GET", f"{BASE_URL}/api/v6/chat", 
                    params={"message": q, "conversation_id": conv_id, "lang": "fr"}
                ) as response:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            try:
                                data = json.loads(line[6:])
                                if data.get("type") == "chunk":
                                    response_text += data.get("value", "")
                                elif data.get("type") == "model":
                                    model = data.get("value", "")
                            except:
                                pass
                
                elapsed = time.time() - start
                print(f"🤖 Modèle: {model}")
                print(f"⏱️  Temps: {elapsed:.1f}s")
                print(f"📝 Réponse ({len(response_text)} chars):")
                print("-" * 40)
                print(response_text[:500])
                print("-" * 40)
                
            except Exception as e:
                print(f"❌ Erreur: {e}")
            
            await asyncio.sleep(0.5)
    
    print("\n✅ TEST TERMINÉ")

if __name__ == "__main__":
    asyncio.run(test_single())
