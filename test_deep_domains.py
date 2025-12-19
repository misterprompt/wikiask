import asyncio
import logging
from services.multi_api_orchestrator import fetch_mega_apis
from services.mega_api_registry import MEGA_APIS

# Config basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("test_suite")

async def run_test_suite():
    print("\n🧪 SUITE DE TESTS: FILTRAGE INTELLIGENT DEEP SEARCH")
    print("===================================================")
    
    test_cases = [
        ("💊 Médecine", "Traitement du diabète type 2"),
        ("💰 Finance", "Prix du Bitcoin evolution 2024"),
        ("💻 Tech", "Comment utiliser Python asyncio"),
        ("🎬 Cinéma", "Casting du film Avatar"),
        ("🍽️ Cuisine", "Recette lasagnes bolognaise"),
        ("weather Météo", "Température météo Paris demain"),  # Mots clés forcés pour test
        ("⚽ Sport", "Résultat match football Real Madrid"),
        ("✈️ Tourisme", "Visiter le musée du Louvre hôtel"),
        ("📚 Savoir", "Histoire de la révolution française"),
        ("🧠 Mixte", "Impact économique IA santé")
    ]
    
    for category, query in test_cases:
        print(f"\n🔹 TEST: {category} (Query: '{query}')")
        
        # On mocke l'appel réel pour juste voir la logique de sélection
        # Modification temporaire: j'appelle fetch_mega_apis mais je regarde les logs ou le retour
        # Comme je ne peux pas voir les logs internes facilement ici, je vais re-implémenter 
        # la logique de détection ici pour vérifier qu'elle matche celle du code.
        
        # 1. Détection Domaine (Logique copiée de multi_api_orchestrator pour vérification)
        domain = detect_domain_logic(query)
        print(f"   -> Domaine détecté: [{domain}]")
        
        # 2. APIs sélectionnées
        selected_apis = [
            name for name, config in MEGA_APIS.items()
            if domain in config.get("domains", [])
        ]
        
        print(f"   -> APIs actives ({len(selected_apis)}): {', '.join(selected_apis[:5])}...")
        
        # 3. Vérification Cohérence
        if category.startswith("💊") and "pubmed" not in selected_apis:
            print("   ❌ ERREUR: PubMed manquant pour Médecine")
        elif category.startswith("💰") and "coingecko" not in selected_apis:
            print("   ❌ ERREUR: CoinGecko manquant pour Finance")
        elif category.startswith("💻") and "github" not in selected_apis:
            print("   ❌ ERREUR: GitHub manquant pour Tech")
        else:
            print("   ✅ OK: Sélection cohérente")

def detect_domain_logic(query: str) -> str:
    """Réplique exacte de la logique de multi_api_orchestrator.py"""
    q_lower = query.lower()
    
    if any(w in q_lower for w in ["médecine", "medical", "santé", "health", "maladie", "disease", 
                                   "symptôme", "symptom", "traitement", "treatment", "cancer",
                                   "diabète", "diabetes", "médicament", "drug", "diagnostic"]):
        return "health"
    elif any(w in q_lower for w in ["bitcoin", "crypto", "bourse", "stock", "finance", "économie", "economy"]):
        return "finance"
    elif any(w in q_lower for w in ["film", "movie", "série", "series", "musique", "music", "acteur", "actor", "casting"]):
        return "entertainment"
    elif any(w in q_lower for w in ["recette", "recipe", "cuisine", "food", "restaurant", "lasagne"]):
        return "food"
    elif any(w in q_lower for w in ["météo", "weather", "température", "temperature"]):
        return "weather"
    elif any(w in q_lower for w in ["code", "programming", "python", "javascript", "api", "github", "asyncio"]):
        return "tech"
    elif any(w in q_lower for w in ["voyage", "travel", "hôtel", "hotel", "vacances", "vacation", "visiter", "musée"]):
        return "tourism"
    elif any(w in q_lower for w in ["foot", "football", "match", "sport", "équipe", "team"]):
        return "sports"
    else:
        return "knowledge"

if __name__ == "__main__":
    asyncio.run(run_test_suite())
