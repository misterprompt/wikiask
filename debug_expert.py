import asyncio
import os
import sys

# Ajouter le dossier courant au path pour les imports
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from services.interfaces.factory import interface_factory
from endpoints.deep_search import fetch_aggregator

async def test_expert_pipeline(query):
    print(f"\n🔍 TEST: '{query}'")
    
    # 1. Test Factory
    print("1️⃣ TESTING FACTORY...")
    expert = interface_factory.get_interface(query)
    print(f"   ► Expert trouvé: {expert.DOMAIN_NAME}")
    
    if expert.DOMAIN_NAME == "knowledge":
        print("   ⚠️ FALLBACK KNOWLEDGE (Pas d'expert spécifique trouvé)")
    else:
        print("   ✅ Expert Spécifique OK")
        
        # 2. Test Extraction
        print("\n2️⃣ TESTING EXTRACTION...")
        params = expert.extract_params(query)
        print(f"   ► Params: {params}")
        
        # 3. Test Fetch Real
        print("\n3️⃣ TESTING FETCH (REAL API CALL)...")
        try:
            data = await expert.fetch_deep_data(query, params)
            if data and data.get("success"):
                print("   ✅ SUCCESS! Données reçues.")
                print(f"   ► Sources: {data.get('sources')}")
                print(f"   ► Context Length: {len(data.get('context', ''))} chars")
                print(f"   ► Aperçu: {data.get('context', '')[:200]}...")
            else:
                print("   ❌ FAILURE. Réponse vide ou erreur.")
                print(f"   ► Data: {data}")
        except Exception as e:
            print(f"   ❌ CRASH: {e}")

    # 4. Test fetch_aggregator integration
    print("\n4️⃣ TESTING fetch_aggregator('expert_domain')...")
    res = await fetch_aggregator("expert_domain", query)
    print(f"   ► Count: {res.get('count')}")
    if res.get('count') > 0:
        print(f"   ► Result 1 Snippet: {res['results'][0]['snippet'][:100]}...")
    else:
        print("   ❌ fetch_aggregator a retourné 0 résultat.")

if __name__ == "__main__":
    queries = ["diabete comment soigner", "cours du bitcoin", "meteo paris"]
    for q in queries:
        asyncio.run(test_expert_pipeline(q))
