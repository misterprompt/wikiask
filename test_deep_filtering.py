import asyncio
import httpx
import json

async def test_deep_search_filtering():
    print("🧪 TEST FILTRAGE DOMAINE (IA en médecine)")
    print("=" * 50)
    
    url = "http://localhost:8001/api/v6/deep-search"
    params = {"q": "IA en médecine"}
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            # On stream la réponse
            providers_seen = set()
            async with client.stream("GET", url, params=params) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        try:
                            # Le format est parfois un JSON partiel ou complet selon l'implémentation
                            # Ici on cherche juste les sources dans le JSON final
                            data = json.loads(line[6:])
                            if "sources" in data:
                                for source in data["sources"]:
                                    providers_seen.add(source.get("provider", "Inconnu"))
                        except:
                            pass
            
            print("\n📡 Providers consultés :")
            for p in sorted(list(providers_seen)):
                print(f" - {p}")
                
            # Vérification
            undesired = ["coingecko", "musicbrainz", "fixer", "open_meteo"]
            found_undesired = [p for p in providers_seen if p in undesired]
            
            if found_undesired:
                print(f"\n❌ ÉCHEC: Providers non pertinents trouvés: {found_undesired}")
            else:
                print("\n✅ SUCCÈS: Aucun provider hors-sujet détecté !")
                
        except Exception as e:
            print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    asyncio.run(test_deep_search_filtering())
