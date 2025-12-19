"""
🔬 TEST COMPARATIF: Claude Haiku vs Mistral
============================================
Compare les deux IA sur les mêmes questions
"""

import asyncio
import httpx
import json
import time

BASE_URL = "http://localhost:8001"

# Questions de test
TEST_QUESTIONS = [
    "Météo Tel Aviv",
    "Comment m'habiller pour Tel Aviv ?",
    "Et pour Paris ?",
    "Quel temps fait-il à Paris aujourd'hui ?",
]

async def test_chat(question: str, conv_id: str) -> dict:
    """Test une question et retourne la réponse."""
    start = time.time()
    full_response = ""
    model_used = ""
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            async with client.stream("GET", f"{BASE_URL}/api/v6/chat", 
                params={"message": question, "conversation_id": conv_id, "lang": "fr"}
            ) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        try:
                            data = json.loads(line[6:])
                            if data.get("type") == "chunk":
                                full_response += data.get("value", "")
                            elif data.get("type") == "model":
                                model_used = data.get("value", "")
                        except:
                            pass
        except Exception as e:
            return {"error": str(e)}
    
    elapsed = time.time() - start
    
    return {
        "question": question,
        "model": model_used,
        "response": full_response[:200] + "..." if len(full_response) > 200 else full_response,
        "response_length": len(full_response),
        "time_seconds": round(elapsed, 2)
    }

async def main():
    print("=" * 60)
    print("🔬 TEST COMPARATIF: Claude Haiku")
    print("=" * 60)
    
    conv_id = f"test_claude_{int(time.time())}"
    
    for i, question in enumerate(TEST_QUESTIONS, 1):
        print(f"\n{'─' * 60}")
        print(f"❓ Question {i}/{len(TEST_QUESTIONS)}: {question}")
        print(f"{'─' * 60}")
        
        result = await test_chat(question, conv_id)
        
        if "error" in result:
            print(f"❌ Erreur: {result['error']}")
        else:
            print(f"🤖 Modèle: {result['model']}")
            print(f"⏱️  Temps: {result['time_seconds']}s")
            print(f"📝 Longueur: {result['response_length']} caractères")
            print(f"\n📄 Réponse:")
            print(result['response'])
        
        # Pause entre les questions
        await asyncio.sleep(1)
    
    print("\n" + "=" * 60)
    print("✅ TEST TERMINÉ")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
