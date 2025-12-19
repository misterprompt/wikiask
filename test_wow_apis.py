import asyncio
import logging
import sys
import os
import time

# Ajouter le dossier courant au path pour les imports
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from services.mega_api_registry import mega_api_fetcher, MEGA_APIS

# Config logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("wow_test")

async def test_wow_scenarios():
    print("\n🚀 TEST API 'WOW' & CONCURRENCE")
    print("=================================")
    
    scenarios = [
        ("🌌 Espace", "mars rover photos", "nasa_images"),
        ("🎨 Art", "vincent van gogh", "met_museum"),
        ("🌍 Bio", "panthera leo", "gbif_biodiversity"), # Lion
        ("🎵 Musique", "beatles", "musicbrainz"), # Ou lyrics_ovh
        ("🛠️ Tech", "rust lang", "hackernews")
    ]
    
    total_start = time.time()
    
    for category, query, expected_api in scenarios:
        print(f"\n🔹 Scénario: {category} (Query: '{query}')")
        
        # Trouver le domaine de l'API attendue pour cibler le test
        target_domain = MEGA_APIS[expected_api]["domains"][0]
        
        start = time.time()
        # On force le domaine pour être sûr que l'orchestrateur sélectionnerait ce groupe
        results = await mega_api_fetcher.fetch_all_for_domain(query, target_domain, max_concurrent=50)
        elapsed = time.time() - start
        
        # Analyse des résultats
        found_expected = False
        display_count = 0
        
        print(f"   ⏱️ Temps: {elapsed:.2f}s | APIs répondues: {len(results)}")
        
        for res in results:
            source = res['source']
            if source == expected_api:
                found_expected = True
                data_preview = str(res['data'])[:100] + "..."
                print(f"   ✅ {source}: {data_preview}")
            elif display_count < 3: # Afficher quelques autres pour prouver la richesse
                print(f"      + {source}")
                display_count += 1
                
        if not found_expected:
            print(f"   ❌ ERREUR: L'API attendue '{expected_api}' n'a pas répondu ou n'a rien trouvé.")
            
    total_elapsed = time.time() - total_start
    print(f"\n🏁 FIN DES TESTS en {total_elapsed:.2f}s")
    await mega_api_fetcher.close()

if __name__ == "__main__":
    if os.name == 'nt':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(test_wow_scenarios())
