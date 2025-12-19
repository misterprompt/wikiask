
import asyncio
import httpx
import json

BASE_URL = "http://localhost:8001"

async def test_chat_repetition():
    print("🚀 TEST CHAT REPETITIONS")
    
    conv_id = f"test_repeat_{int(asyncio.get_event_loop().time())}"
    
    # Séquence de questions conversationnelles
    questions = [
        "Météo Tel Aviv",
        "Comment m'habiller ?",
        "Comment m'habiller ?",  # Répétition volontaire pour voir si contexte maintenu
        "Et pour demain ?",
        "Et à Paris ?",
        "Comment m'habiller ?"   # Devrait maintenant répondre pour Paris
    ]
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        for i, q in enumerate(questions):
            print(f"\n{i+1}. Envoi: '{q}'")
            
            full_response = ""
            search_topic = "N/A"
            
            try:
                async with client.stream("GET", f"{BASE_URL}/api/v6/chat", params={"message": q, "conversation_id": conv_id, "lang": "fr"}) as response:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            try:
                                data = json.loads(line[6:])
                                
                                if data.get("type") == "searching":
                                    tops = data.get("topics", [])
                                    if tops: search_topic = tops[0]
                                    print(f"   🔍 RECHERCHE: {search_topic}")
                                
                                if data.get("type") == "chunk":
                                    full_response += data.get("value", "")
                            except:
                                pass
                
                print(f"   🤖 RÉPONSE: {full_response[:100]}...")
                
            except Exception as e:
                print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    asyncio.run(test_chat_repetition())
