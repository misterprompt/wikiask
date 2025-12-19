# -*- coding: utf-8 -*-
"""
🔍 SEO CONTENT GENERATOR
========================
Génère du contenu SEO de haute qualité automatiquement
pour ranker sur Google et générer du trafic organique.
"""

import asyncio
import httpx
import os
import json
import logging
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

# Clé Groq pour génération
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# ══════════════════════════════════════════════════════════════════════════════
# CATÉGORIES SEO À INDEXER
# ══════════════════════════════════════════════════════════════════════════════

SEO_CATEGORIES = {
    "tech": {
        "title": "Tech & IA",
        "keywords": [
            "intelligence artificielle 2025",
            "chatgpt vs gemini",
            "meilleur smartphone 2025",
            "apprendre python",
            "cybersécurité débutant",
            "développeur salaire france",
            "machine learning tutoriel",
            "blockchain explication simple",
            "metaverse c'est quoi",
            "ordinateur quantique",
            "programmation javascript",
            "react vs vue",
            "docker tutoriel",
            "kubernetes débutant",
            "cloud computing avantages",
        ],
    },
    "finance": {
        "title": "Finance & Crypto",
        "keywords": [
            "bitcoin prédiction 2025",
            "investir en bourse débutant",
            "meilleure crypto 2025",
            "etf c'est quoi",
            "épargne vs investissement",
            "impôts crypto france",
            "trading pour débutant",
            "ethereum vs solana",
            "pea avantages",
            "dividendes comment ça marche",
            "inflation 2025",
            "immobilier vs bourse",
            "assurance vie rendement",
            "retraite combien épargner",
            "budget mensuel famille",
        ],
    },
    "sante": {
        "title": "Santé & Bien-être",
        "keywords": [
            "perdre du poids naturellement",
            "méditation débutant",
            "sommeil améliorer",
            "stress gestion",
            "alimentation équilibrée",
            "sport à la maison",
            "mal de dos solutions",
            "vitamine d bienfaits",
            "jeûne intermittent",
            "yoga débutant",
            "anxiété solutions naturelles",
            "cholestérol régime",
            "diabète prévention",
            "système immunitaire renforcer",
            "fatigue chronique causes",
        ],
    },
    "voyage": {
        "title": "Voyage & Tourisme",
        "keywords": [
            "voyage pas cher 2025",
            "meilleures destinations europe",
            "visiter japon budget",
            "road trip usa",
            "bali guide complet",
            "visa thailande français",
            "voyager seul conseils",
            "sac à dos voyage",
            "camping sauvage france",
            "vol pas cher astuces",
            "airbnb vs hotel",
            "vacances famille france",
            "randonnée alpes",
            "croisière méditerranée",
            "city trip amsterdam",
        ],
    },
    "cuisine": {
        "title": "Cuisine & Recettes",
        "keywords": [
            "recette facile rapide",
            "cuisine végétarienne",
            "batch cooking semaine",
            "recette healthy",
            "dessert sans sucre",
            "cuisine japonaise maison",
            "meal prep débutant",
            "recette économique",
            "pain maison facile",
            "smoothie petit déjeuner",
            "cuisine italienne authentique",
            "barbecue recettes",
            "apéro dinatoire",
            "gateau anniversaire",
            "soupe hiver",
        ],
    },
    "carriere": {
        "title": "Carrière & Emploi",
        "keywords": [
            "reconversion professionnelle 2025",
            "cv parfait modèle",
            "entretien embauche conseils",
            "négocier salaire",
            "télétravail avantages",
            "freelance démarrer",
            "linkedin optimiser profil",
            "démission comment faire",
            "formation gratuite en ligne",
            "métiers qui recrutent 2025",
            "burn out signes",
            "gestion du temps",
            "productivité astuces",
            "leadership qualités",
            "management équipe",
        ],
    },
    "education": {
        "title": "Éducation & Apprentissage",
        "keywords": [
            "apprendre anglais gratuit",
            "mémorisation techniques",
            "études à l'étranger",
            "parcoursup conseils",
            "bac révisions",
            "orientation scolaire",
            "école de commerce classement",
            "alternance avantages",
            "cours particuliers",
            "lecture rapide",
            "concentration améliorer",
            "examens stress",
            "dissertation méthode",
            "maths facile",
            "histoire de france",
        ],
    },
    "maison": {
        "title": "Maison & Déco",
        "keywords": [
            "décoration salon moderne",
            "rangement marie kondo",
            "bricolage débutant",
            "jardin potager",
            "plantes intérieur",
            "rénovation maison budget",
            "économie énergie maison",
            "isolation thermique",
            "peinture choisir couleur",
            "meuble ikea hack",
            "nettoyage naturel",
            "désencombrer maison",
            "feng shui principes",
            "smart home domotique",
            "achat immobilier premier",
        ],
    },
}

# ══════════════════════════════════════════════════════════════════════════════
# GÉNÉRATEUR DE CONTENU SEO
# ══════════════════════════════════════════════════════════════════════════════

class SEOContentGenerator:
    """Génère du contenu SEO de haute qualité."""
    
    def __init__(self):
        self.http_client = None
    
    async def _get_client(self):
        if self.http_client is None or self.http_client.is_closed:
            self.http_client = httpx.AsyncClient(timeout=30.0)
        return self.http_client
    
    async def generate_seo_content(self, keyword: str, category: str) -> Dict[str, Any]:
        """Génère un article SEO complet pour un mot-clé."""
        
        prompt = f"""Tu es un expert SEO. Génère un article COMPLET et OPTIMISÉ pour le mot-clé: "{keyword}"

RÈGLES SEO STRICTES:
1. Titre accrocheur avec le mot-clé (H1)
2. Introduction engageante (100-150 mots)
3. 4-6 sous-titres (H2) pertinents
4. Contenu informatif et utile (800-1200 mots total)
5. Liste à puces pour la lisibilité
6. Conclusion avec appel à l'action
7. FAQ avec 3-5 questions fréquentes

FORMAT DE RÉPONSE (JSON):
{{
    "title": "Titre SEO optimisé",
    "meta_description": "Description 150-160 caractères pour Google",
    "slug": "url-friendly-slug",
    "introduction": "Introduction engageante...",
    "sections": [
        {{"h2": "Titre section", "content": "Contenu de la section..."}}
    ],
    "faq": [
        {{"question": "Question?", "answer": "Réponse..."}}
    ],
    "conclusion": "Conclusion avec CTA..."
}}

QUALITÉ: L'article doit être informatif, bien structuré, et apporter une vraie valeur au lecteur. Pas de contenu générique ou de remplissage.
"""
        
        try:
            client = await self._get_client()
            resp = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 4000,
                    "temperature": 0.7
                }
            )
            
            if resp.status_code == 200:
                content = resp.json()["choices"][0]["message"]["content"]
                
                # Parser le JSON
                try:
                    # Trouver le JSON dans la réponse
                    start = content.find('{')
                    end = content.rfind('}') + 1
                    if start >= 0 and end > start:
                        article = json.loads(content[start:end])
                        article["keyword"] = keyword
                        article["category"] = category
                        article["generated_at"] = datetime.now().isoformat()
                        return article
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse JSON for keyword: {keyword}")
                    return None
            else:
                logger.error(f"Groq API error: {resp.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error generating content for {keyword}: {e}")
            return None
    
    async def generate_batch(self, keywords: List[str], category: str) -> List[Dict]:
        """Génère du contenu pour plusieurs mots-clés."""
        results = []
        for keyword in keywords:
            article = await self.generate_seo_content(keyword, category)
            if article:
                results.append(article)
            await asyncio.sleep(1)  # Rate limiting
        return results
    
    def get_all_keywords(self) -> List[Dict[str, str]]:
        """Retourne tous les mots-clés avec leur catégorie."""
        all_keywords = []
        for cat_id, cat_data in SEO_CATEGORIES.items():
            for keyword in cat_data["keywords"]:
                all_keywords.append({
                    "keyword": keyword,
                    "category": cat_id,
                    "category_title": cat_data["title"]
                })
        return all_keywords


# ══════════════════════════════════════════════════════════════════════════════
# LISTE DES PAGES SEO À GÉNÉRER (120+ pages)
# ══════════════════════════════════════════════════════════════════════════════

def get_seo_pages_list() -> List[Dict]:
    """Retourne la liste de toutes les pages SEO à créer."""
    pages = []
    for cat_id, cat_data in SEO_CATEGORIES.items():
        for keyword in cat_data["keywords"]:
            slug = keyword.lower().replace(" ", "-").replace("'", "")
            pages.append({
                "keyword": keyword,
                "category": cat_id,
                "category_title": cat_data["title"],
                "slug": slug,
                "url": f"/recherche/{slug}"
            })
    return pages


# Instance globale
seo_generator = SEOContentGenerator()

# Export
__all__ = ["seo_generator", "SEO_CATEGORIES", "get_seo_pages_list"]
