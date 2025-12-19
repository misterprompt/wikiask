
import asyncio
import httpx
import json
import sys

BASE_URL = "http://localhost:8001"

async def test_chat_context():
    print("🚀 TEST CONTEXTUALISATION CHAT")
    
    # 1. Première question : Contexte
    print("\n1. Envoi 'Météo Tel Aviv'...")
    conv_id = f"test_context_{int(asyncio.get_event_loop().time())}"
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        # Question 1
        async with client.stream("GET", f"{BASE_URL}/api/v6/chat", params={"message": "Météo Tel Aviv", "conversation_id": conv_id, "lang": "fr"}) as response:
            async for line in response.aiter_lines():
                pass # On ignore la réponse, on veut juste l'historique
        
        print("✅ Question 1 terminée (Historique créé)")
        
        # 2. Deuxième question : Ambiguë (nécessite contexte)
        print("\n2. Envoi 'Comment m'habiller ?' (attente reformulation)...")
        
        last_search_topic = ""
        
        async with client.stream("GET", f"{BASE_URL}/api/v6/chat", params={"message": "Comment m'habiller ?", "conversation_id": conv_id, "lang": "fr"}) as response:
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    try:
                        data = json.loads(line[6:])
                        
                        # On cherche l'event 'searching' qui contient la query reformulée
                        if data.get("type") == "searching":
                            topics = data.get("topics", [])
                            if topics:
                                last_search_topic = topics[0]
                                print(f"🔍 SEARCH TOPIC DÉTECTÉ: '{last_search_topic}'")
                        
                        if data.get("type") == "chunk":
                            sys.stdout.write(data.get("value", ""))
                            sys.stdout.flush()
                            
                    except:
                        pass
        
        print("\n\n📊 ANALYSE RÉSULTAT:")
        if "Tel Aviv" in last_search_topic or "météo" in last_search_topic.lower():
            print("✅ SUCCÈS: La requête a été reformulée avec le contexte!")
            print(f"   Requête originale: 'Comment m'habiller ?'")
            print(f"   Requête reformulée: '{last_search_topic}'")
        else:
            print("❌ ÉCHEC: La requête n'a PAS été reformulée correctement.")
            print(f"   Requête utilisée: '{last_search_topic}'")

if __name__ == "__main__":
    asyncio.run(test_chat_context())
