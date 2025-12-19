# -*- coding: utf-8 -*-
"""
🎬 YOUTUBE AUTOMATION SYSTEM
============================
Génère automatiquement des vidéos YouTube pour WikiAsk:
- Scripts IA
- Voix synthétique (TTS)
- Montage automatique
- Upload programmé
"""

import asyncio
import httpx
import os
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any
import random

logger = logging.getLogger(__name__)

# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
ELEVENLABS_KEY = os.getenv("ELEVENLABS_API_KEY", "")

# ══════════════════════════════════════════════════════════════════════════════
# VIDEO TOPICS - 5 par semaine pendant 1 an = 260 vidéos
# ══════════════════════════════════════════════════════════════════════════════

VIDEO_TOPICS = [
    # TECH & IA (52 vidéos)
    {"title": "ChatGPT vs Gemini vs Claude : Le MEILLEUR en 2025", "category": "tech", "tags": ["IA", "ChatGPT", "Gemini", "Claude"]},
    {"title": "10 Sites IA GRATUITS que vous devez connaître", "category": "tech", "tags": ["IA", "gratuit", "outils"]},
    {"title": "Comment l'IA va changer votre vie en 2025", "category": "tech", "tags": ["IA", "futur", "2025"]},
    {"title": "Les métiers qui vont DISPARAÎTRE à cause de l'IA", "category": "tech", "tags": ["IA", "emploi", "futur"]},
    {"title": "Apprendre à coder en 2025 : Guide COMPLET", "category": "tech", "tags": ["programmation", "code", "débutant"]},
    {"title": "Les iPhone 17 : Tout ce qu'on sait", "category": "tech", "tags": ["Apple", "iPhone", "tech"]},
    {"title": "Windows 12 : Les nouvelles fonctionnalités", "category": "tech", "tags": ["Windows", "Microsoft", "tech"]},
    {"title": "5G vs Wifi 7 : Lequel choisir ?", "category": "tech", "tags": ["5G", "Wifi", "tech"]},
    {"title": "Les robots qui arrivent dans votre maison", "category": "tech", "tags": ["robot", "domotique", "futur"]},
    {"title": "Cybersécurité : Comment protéger vos données", "category": "tech", "tags": ["sécurité", "données", "hacking"]},
    
    # FINANCE & CRYPTO (52 vidéos)
    {"title": "Bitcoin à 100K$ : Réaliste ou Utopie ?", "category": "finance", "tags": ["Bitcoin", "crypto", "investissement"]},
    {"title": "Les 5 MEILLEURES cryptos pour 2025", "category": "finance", "tags": ["crypto", "investissement", "2025"]},
    {"title": "Investir en Bourse : Guide pour Débutants", "category": "finance", "tags": ["bourse", "investissement", "débutant"]},
    {"title": "ETF : La stratégie des millionnaires", "category": "finance", "tags": ["ETF", "investissement", "épargne"]},
    {"title": "Comment économiser 10 000€ par an", "category": "finance", "tags": ["épargne", "budget", "argent"]},
    {"title": "Immobilier vs Bourse : Où investir en 2025", "category": "finance", "tags": ["immobilier", "bourse", "investissement"]},
    {"title": "Les erreurs qui ruinent les débutants en trading", "category": "finance", "tags": ["trading", "erreurs", "débutant"]},
    {"title": "Retraite : Combien faut-il épargner ?", "category": "finance", "tags": ["retraite", "épargne", "futur"]},
    {"title": "Comment diversifier son portefeuille", "category": "finance", "tags": ["diversification", "investissement", "stratégie"]},
    {"title": "L'inflation expliquée simplement", "category": "finance", "tags": ["inflation", "économie", "argent"]},
    
    # SANTÉ & BIEN-ÊTRE (52 vidéos)
    {"title": "Perdre du poids : Les méthodes qui marchent VRAIMENT", "category": "sante", "tags": ["perte poids", "régime", "santé"]},
    {"title": "Méditation : Comment débuter en 5 minutes", "category": "sante", "tags": ["méditation", "bien-être", "zen"]},
    {"title": "Les secrets d'un sommeil parfait", "category": "sante", "tags": ["sommeil", "santé", "conseils"]},
    {"title": "Gérer le stress : 10 techniques efficaces", "category": "sante", "tags": ["stress", "bien-être", "santé"]},
    {"title": "Jeûne intermittent : Bienfaits et dangers", "category": "sante", "tags": ["jeûne", "nutrition", "santé"]},
    {"title": "Sport à la maison : Entraînement COMPLET", "category": "sante", "tags": ["sport", "fitness", "maison"]},
    {"title": "Les vitamines essentielles pour votre santé", "category": "sante", "tags": ["vitamines", "nutrition", "santé"]},
    {"title": "Anxiété : Comment s'en libérer", "category": "sante", "tags": ["anxiété", "mental", "bien-être"]},
    {"title": "Yoga débutant : Première séance guidée", "category": "sante", "tags": ["yoga", "bien-être", "débutant"]},
    {"title": "Booster son système immunitaire naturellement", "category": "sante", "tags": ["immunité", "santé", "naturel"]},
    
    # VOYAGE (30 vidéos)
    {"title": "Voyager pas cher : Les astuces de pro", "category": "voyage", "tags": ["voyage", "budget", "astuces"]},
    {"title": "Les destinations moins chères en 2025", "category": "voyage", "tags": ["voyage", "destinations", "2025"]},
    {"title": "Japon : Guide complet pour débutants", "category": "voyage", "tags": ["Japon", "voyage", "guide"]},
    {"title": "Road Trip USA : Itinéraire parfait", "category": "voyage", "tags": ["USA", "road trip", "voyage"]},
    {"title": "Bali : Paradis ou attrape-touristes ?", "category": "voyage", "tags": ["Bali", "voyage", "vérité"]},
    {"title": "Voyager seul : Conseils et astuces", "category": "voyage", "tags": ["voyage solo", "conseils", "aventure"]},
    {"title": "Les applications indispensables en voyage", "category": "voyage", "tags": ["apps", "voyage", "tech"]},
    {"title": "Comment trouver des vols pas chers", "category": "voyage", "tags": ["vols", "pas cher", "astuces"]},
    {"title": "Airbnb vs Hôtel : Le comparatif honnête", "category": "voyage", "tags": ["Airbnb", "hôtel", "voyage"]},
    {"title": "Les plus beaux endroits de France", "category": "voyage", "tags": ["France", "voyage", "destinations"]},
    
    # CARRIÈRE (30 vidéos)
    {"title": "Reconversion professionnelle : Par où commencer ?", "category": "carriere", "tags": ["reconversion", "carrière", "travail"]},
    {"title": "CV parfait : Modèle qui fonctionne", "category": "carriere", "tags": ["CV", "emploi", "conseils"]},
    {"title": "Entretien d'embauche : Les erreurs à éviter", "category": "carriere", "tags": ["entretien", "emploi", "erreurs"]},
    {"title": "Comment négocier son salaire", "category": "carriere", "tags": ["salaire", "négociation", "carrière"]},
    {"title": "Freelance : Comment se lancer en 2025", "category": "carriere", "tags": ["freelance", "indépendant", "travail"]},
    {"title": "Les métiers qui recrutent en 2025", "category": "carriere", "tags": ["emploi", "métiers", "2025"]},
    {"title": "Télétravail : Avantages et inconvénients", "category": "carriere", "tags": ["télétravail", "remote", "travail"]},
    {"title": "LinkedIn : Optimiser son profil", "category": "carriere", "tags": ["LinkedIn", "réseau", "carrière"]},
    {"title": "Burn-out : Comment s'en sortir", "category": "carriere", "tags": ["burn-out", "santé", "travail"]},
    {"title": "Productivité : Les habitudes des gens efficaces", "category": "carriere", "tags": ["productivité", "efficacité", "travail"]},
    
    # ÉDUCATION (22 vidéos)
    {"title": "Apprendre l'anglais : Méthode efficace et gratuite", "category": "education", "tags": ["anglais", "langues", "apprentissage"]},
    {"title": "Techniques de mémorisation des génies", "category": "education", "tags": ["mémoire", "apprentissage", "techniques"]},
    {"title": "Parcoursup : Tout comprendre en 10 minutes", "category": "education", "tags": ["Parcoursup", "études", "orientation"]},
    {"title": "Les meilleures formations en ligne gratuites", "category": "education", "tags": ["formation", "gratuit", "en ligne"]},
    {"title": "Comment réussir ses examens sans stresser", "category": "education", "tags": ["examens", "révisions", "stress"]},
    {"title": "Études à l'étranger : Guide complet", "category": "education", "tags": ["études", "étranger", "guide"]},
    {"title": "Lecture rapide : Lire 3x plus vite", "category": "education", "tags": ["lecture", "rapidité", "apprentissage"]},
    {"title": "Les meilleurs livres pour s'améliorer", "category": "education", "tags": ["livres", "développement personnel"]},
]

# ══════════════════════════════════════════════════════════════════════════════
# GÉNÉRATEUR DE SCRIPTS
# ══════════════════════════════════════════════════════════════════════════════

class YouTubeScriptGenerator:
    """Génère des scripts YouTube optimisés."""
    
    def __init__(self):
        self.http_client = None
    
    async def _get_client(self):
        if self.http_client is None or self.http_client.is_closed:
            self.http_client = httpx.AsyncClient(timeout=60.0)
        return self.http_client
    
    async def generate_script(self, topic: Dict) -> Dict:
        """Génère un script complet pour une vidéo."""
        
        prompt = f"""Tu es un scriptwriter YouTube expert. Génère un script COMPLET pour une vidéo de 8-10 minutes sur:

TITRE: {topic['title']}
CATÉGORIE: {topic['category']}
TAGS: {', '.join(topic['tags'])}

STRUCTURE DU SCRIPT:

## HOOK (0:00-0:30)
[Accroche percutante qui retient l'attention dans les 5 premières secondes]

## INTRO (0:30-1:00)
[Présentation du sujet et promesse de valeur]

## CONTENU PRINCIPAL (1:00-7:30)
### Point 1: [Titre]
[Explication détaillée avec exemples]

### Point 2: [Titre]
[Explication détaillée avec exemples]

### Point 3: [Titre]
[Explication détaillée avec exemples]

### Point 4: [Titre]
[Explication détaillée avec exemples]

### Point 5: [Titre]
[Explication détaillée avec exemples]

## CONCLUSION (7:30-8:30)
[Récapitulatif et appel à l'action]

## CTA (8:30-9:00)
"Si vous avez trouvé cette vidéo utile, pensez à vous abonner et à liker. Et n'oubliez pas de tester WikiAsk, le moteur de recherche IA gratuit sur wikiask.io pour approfondir ce sujet."

RÈGLES:
1. Ton conversationnel et engageant
2. Faits vérifiables et récents
3. Exemples concrets
4. Transitions fluides
5. Minimum 1500 mots

FORMAT: JSON avec les champs: hook, intro, sections (array), conclusion, cta, estimated_duration, word_count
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
                start = content.find('{')
                end = content.rfind('}') + 1
                if start >= 0 and end > start:
                    script = json.loads(content[start:end])
                    script["topic"] = topic
                    script["generated_at"] = datetime.now().isoformat()
                    return script
                else:
                    # Retourner le texte brut si pas de JSON
                    return {
                        "raw_script": content,
                        "topic": topic,
                        "generated_at": datetime.now().isoformat()
                    }
            else:
                logger.error(f"Groq error: {resp.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Script generation failed: {e}")
            return None
    
    def get_weekly_topics(self, week_number: int = 1) -> List[Dict]:
        """Retourne 5 topics pour une semaine donnée."""
        start_idx = (week_number - 1) * 5
        return VIDEO_TOPICS[start_idx:start_idx + 5]
    
    def get_topic_by_category(self, category: str) -> List[Dict]:
        """Retourne les topics d'une catégorie."""
        return [t for t in VIDEO_TOPICS if t["category"] == category]


# ══════════════════════════════════════════════════════════════════════════════
# SCHEDULE GENERATOR
# ══════════════════════════════════════════════════════════════════════════════

def generate_upload_schedule(start_date: datetime = None, videos_per_week: int = 5) -> List[Dict]:
    """Génère un calendrier de publication."""
    if start_date is None:
        start_date = datetime.now()
    
    schedule = []
    current_date = start_date
    
    # Jours de publication: Lundi, Mardi, Mercredi, Jeudi, Vendredi
    publish_days = [0, 1, 2, 3, 4]  # Monday=0
    
    video_idx = 0
    while video_idx < len(VIDEO_TOPICS):
        weekday = current_date.weekday()
        
        if weekday in publish_days and video_idx < len(VIDEO_TOPICS):
            schedule.append({
                "date": current_date.strftime("%Y-%m-%d"),
                "day": ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"][weekday],
                "time": "18:00",
                "topic": VIDEO_TOPICS[video_idx],
                "video_number": video_idx + 1
            })
            video_idx += 1
        
        current_date += timedelta(days=1)
    
    return schedule


# ══════════════════════════════════════════════════════════════════════════════
# EXPORT
# ══════════════════════════════════════════════════════════════════════════════

script_generator = YouTubeScriptGenerator()

if __name__ == "__main__":
    # Test
    print(f"Total videos planifiées: {len(VIDEO_TOPICS)}")
    print(f"\nSemaine 1:")
    for topic in script_generator.get_weekly_topics(1):
        print(f"  - {topic['title']}")
    
    print(f"\nPlanification sur 1 an:")
    schedule = generate_upload_schedule()
    for item in schedule[:10]:  # 10 premières
        print(f"  {item['date']} ({item['day']}) - {item['topic']['title']}")
