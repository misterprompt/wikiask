# -*- coding: utf-8 -*-
"""
🎬 YOUTUBE AUTOMATION SERVICE
=============================
Intégré au cerveau pour générer des vidéos YouTube automatiquement:
- Génération de scripts IA
- Voix synthétique (TTS via ElevenLabs ou edge-tts)
- Planification des uploads
"""

import asyncio
import httpx
import os
import json
import logging
import random
import subprocess
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
ELEVENLABS_KEY = os.getenv("ELEVENLABS_API_KEY", "")

# Dossier de sortie
OUTPUT_DIR = Path("/tmp/youtube_videos")
OUTPUT_DIR.mkdir(exist_ok=True)

# ══════════════════════════════════════════════════════════════════════════════
# 100+ SUJETS VIDÉO (1 an de contenu)
# ══════════════════════════════════════════════════════════════════════════════

VIDEO_TOPICS = [
    # ═══════════════════════════════════════════════════════════════════════════
    # 🔥 TECH & IA - Les plus viraux
    # ═══════════════════════════════════════════════════════════════════════════
    {"id": 1, "title": "ChatGPT vs Gemini vs Claude : Le MEILLEUR en 2025", "category": "tech", "duration": "8-10min"},
    {"id": 2, "title": "10 Sites IA GRATUITS que vous devez connaître", "category": "tech", "duration": "8-10min"},
    {"id": 3, "title": "Comment l'IA va changer votre vie en 2025", "category": "tech", "duration": "10-12min"},
    {"id": 4, "title": "Les métiers qui vont DISPARAÎTRE à cause de l'IA", "category": "tech", "duration": "8-10min"},
    {"id": 5, "title": "Apprendre à coder en 2025 : Guide COMPLET", "category": "tech", "duration": "12-15min"},
    {"id": 6, "title": "WikiAsk : Le moteur de recherche IA GRATUIT", "category": "tech", "duration": "5-7min"},
    {"id": 7, "title": "Les meilleurs outils IA pour étudiants", "category": "tech", "duration": "8-10min"},
    {"id": 8, "title": "Créer des images avec l'IA : Guide complet", "category": "tech", "duration": "10-12min"},
    {"id": 9, "title": "L'IA peut-elle remplacer Google ?", "category": "tech", "duration": "8-10min"},
    {"id": 10, "title": "Les dangers de l'IA : Ce qu'on ne vous dit pas", "category": "tech", "duration": "10-12min"},
    
    # 🆕 IA NOUVEAUTÉS 2025
    {"id": 11, "title": "Sora d'OpenAI expliqué en 5 minutes", "category": "tech", "duration": "5-7min"},
    {"id": 12, "title": "GPT-5 : Ce qu'on sait déjà", "category": "tech", "duration": "8-10min"},
    {"id": 13, "title": "DeepSeek V3 : L'IA chinoise qui défie OpenAI", "category": "tech", "duration": "8-10min"},
    {"id": 14, "title": "Agents IA autonomes : Le futur est là", "category": "tech", "duration": "10-12min"},
    {"id": 15, "title": "Cursor IDE : Coder avec l'IA en 2025", "category": "tech", "duration": "8-10min"},
    {"id": 16, "title": "Claude 3.5 vs GPT-4 Turbo : Comparatif", "category": "tech", "duration": "8-10min"},
    {"id": 17, "title": "Les IAs open source à connaître", "category": "tech", "duration": "8-10min"},
    {"id": 18, "title": "Prompt Engineering : Maîtriser l'IA", "category": "tech", "duration": "12-15min"},
    {"id": 19, "title": "Apple Intelligence : iPhone et IA", "category": "tech", "duration": "8-10min"},
    {"id": 20, "title": "Microsoft Copilot : Vaut-il le coup ?", "category": "tech", "duration": "8-10min"},
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 💰 FINANCE & CRYPTO - Fort engagement
    # ═══════════════════════════════════════════════════════════════════════════
    {"id": 21, "title": "Bitcoin à 100K$ : Réaliste ou Utopie ?", "category": "finance", "duration": "8-10min"},
    {"id": 22, "title": "Les 5 MEILLEURES cryptos pour 2025", "category": "finance", "duration": "10-12min"},
    {"id": 23, "title": "Investir en Bourse : Guide pour Débutants", "category": "finance", "duration": "12-15min"},
    {"id": 24, "title": "ETF : La stratégie des millionnaires", "category": "finance", "duration": "8-10min"},
    {"id": 25, "title": "Comment économiser 10 000€ par an", "category": "finance", "duration": "8-10min"},
    {"id": 26, "title": "Immobilier vs Bourse : Où investir en 2025", "category": "finance", "duration": "10-12min"},
    {"id": 27, "title": "Les erreurs qui ruinent les débutants en trading", "category": "finance", "duration": "8-10min"},
    {"id": 28, "title": "Vivre des dividendes : Combien faut-il ?", "category": "finance", "duration": "10-12min"},
    {"id": 29, "title": "L'inflation expliquée en 5 minutes", "category": "finance", "duration": "5-7min"},
    {"id": 30, "title": "PEA vs Assurance Vie : Le comparatif", "category": "finance", "duration": "8-10min"},
    
    # 🆕 CRYPTO 2025
    {"id": 31, "title": "Ethereum après le halving : Prédictions", "category": "finance", "duration": "8-10min"},
    {"id": 32, "title": "Solana vs Ethereum : Qui gagne ?", "category": "finance", "duration": "8-10min"},
    {"id": 33, "title": "Les memecoins : Arnaque ou opportunité ?", "category": "finance", "duration": "8-10min"},
    {"id": 34, "title": "Staking crypto : Gagner en dormant", "category": "finance", "duration": "10-12min"},
    {"id": 35, "title": "Impôts crypto France 2025 : Guide complet", "category": "finance", "duration": "12-15min"},
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 🎮 GAMING - Très fort trafic
    # ═══════════════════════════════════════════════════════════════════════════
    {"id": 36, "title": "GTA 6 : TOUT ce qu'on sait", "category": "gaming", "duration": "12-15min"},
    {"id": 37, "title": "Les jeux les plus attendus de 2025", "category": "gaming", "duration": "10-12min"},
    {"id": 38, "title": "PS5 vs Xbox : Lequel choisir en 2025", "category": "gaming", "duration": "10-12min"},
    {"id": 39, "title": "Nintendo Switch 2 : Les rumeurs", "category": "gaming", "duration": "8-10min"},
    {"id": 40, "title": "PC Gamer 1000€ : Configuration parfaite", "category": "gaming", "duration": "10-12min"},
    {"id": 41, "title": "Fortnite Chapitre 6 : Nouveautés", "category": "gaming", "duration": "8-10min"},
    {"id": 42, "title": "Call of Duty 2025 : Leaks et infos", "category": "gaming", "duration": "8-10min"},
    {"id": 43, "title": "Les jeux gratuits à ne pas rater", "category": "gaming", "duration": "8-10min"},
    {"id": 44, "title": "Minecraft en 2025 : Toujours au top ?", "category": "gaming", "duration": "8-10min"},
    {"id": 45, "title": "eSport : Comment devenir pro ?", "category": "gaming", "duration": "12-15min"},
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 🏥 SANTÉ & BIEN-ÊTRE - Evergreen
    # ═══════════════════════════════════════════════════════════════════════════
    {"id": 46, "title": "Perdre du poids : Ce qui marche VRAIMENT", "category": "sante", "duration": "10-12min"},
    {"id": 47, "title": "Méditation : Comment débuter en 5 minutes", "category": "sante", "duration": "5-7min"},
    {"id": 48, "title": "Les secrets d'un sommeil parfait", "category": "sante", "duration": "8-10min"},
    {"id": 49, "title": "Jeûne intermittent : Guide COMPLET", "category": "sante", "duration": "12-15min"},
    {"id": 50, "title": "Gérer le stress : 10 techniques efficaces", "category": "sante", "duration": "8-10min"},
    {"id": 51, "title": "Dopamine detox : Vraiment efficace ?", "category": "sante", "duration": "8-10min"},
    {"id": 52, "title": "Cold exposure : Les bienfaits du froid", "category": "sante", "duration": "8-10min"},
    {"id": 53, "title": "Routine matinale : 5 habitudes puissantes", "category": "sante", "duration": "8-10min"},
    {"id": 54, "title": "Musculation à la maison sans équipement", "category": "sante", "duration": "10-12min"},
    {"id": 55, "title": "Anxiété : 7 solutions naturelles", "category": "sante", "duration": "8-10min"},
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 🎬 STREAMING & ENTERTAINMENT
    # ═══════════════════════════════════════════════════════════════════════════
    {"id": 56, "title": "Les meilleures séries Netflix 2025", "category": "entertainment", "duration": "10-12min"},
    {"id": 57, "title": "Anime à voir absolument cette saison", "category": "entertainment", "duration": "8-10min"},
    {"id": 58, "title": "One Piece Netflix Saison 2 : Attentes", "category": "entertainment", "duration": "8-10min"},
    {"id": 59, "title": "Les films Marvel à venir", "category": "entertainment", "duration": "10-12min"},
    {"id": 60, "title": "Squid Game Saison 2 : Analyse", "category": "entertainment", "duration": "10-12min"},
    {"id": 61, "title": "K-Drama : Les incontournables", "category": "entertainment", "duration": "10-12min"},
    {"id": 62, "title": "Disney+ vs Netflix : Comparatif 2025", "category": "entertainment", "duration": "8-10min"},
    {"id": 63, "title": "Les meilleurs podcasts français", "category": "entertainment", "duration": "8-10min"},
    {"id": 64, "title": "Manga 2025 : Les sorties attendues", "category": "entertainment", "duration": "8-10min"},
    {"id": 65, "title": "Webtoon : Les pépites cachées", "category": "entertainment", "duration": "8-10min"},
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ✈️ VOYAGE - Saisonnier mais fort
    # ═══════════════════════════════════════════════════════════════════════════
    {"id": 66, "title": "Voyager pas cher : Les astuces de pro", "category": "voyage", "duration": "10-12min"},
    {"id": 67, "title": "Les destinations moins chères en 2025", "category": "voyage", "duration": "8-10min"},
    {"id": 68, "title": "Japon : Guide complet pour débutants", "category": "voyage", "duration": "15-20min"},
    {"id": 69, "title": "Road Trip USA : Itinéraire parfait", "category": "voyage", "duration": "12-15min"},
    {"id": 70, "title": "Bali vs Thaïlande : Le match", "category": "voyage", "duration": "10-12min"},
    {"id": 71, "title": "Voyager seul : Conseils essentiels", "category": "voyage", "duration": "8-10min"},
    {"id": 72, "title": "Vols pas chers : Les secrets", "category": "voyage", "duration": "8-10min"},
    {"id": 73, "title": "Digital Nomad : Travailler en voyageant", "category": "voyage", "duration": "12-15min"},
    {"id": 74, "title": "Interrail Europe : Guide 2025", "category": "voyage", "duration": "10-12min"},
    {"id": 75, "title": "Les pays les plus safe pour voyager", "category": "voyage", "duration": "8-10min"},
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 💼 CARRIÈRE & PRODUCTIVITÉ
    # ═══════════════════════════════════════════════════════════════════════════
    {"id": 76, "title": "Reconversion professionnelle : Par où commencer", "category": "carriere", "duration": "10-12min"},
    {"id": 77, "title": "CV parfait : Le modèle qui marche", "category": "carriere", "duration": "8-10min"},
    {"id": 78, "title": "Négocier son salaire : Script complet", "category": "carriere", "duration": "8-10min"},
    {"id": 79, "title": "Freelance : Se lancer en 2025", "category": "carriere", "duration": "12-15min"},
    {"id": 80, "title": "Les métiers qui recrutent en 2025", "category": "carriere", "duration": "10-12min"},
    {"id": 81, "title": "Side hustle : 10 idées rentables", "category": "carriere", "duration": "10-12min"},
    {"id": 82, "title": "LinkedIn : Optimiser son profil", "category": "carriere", "duration": "8-10min"},
    {"id": 83, "title": "Productivité : La méthode Pomodoro", "category": "carriere", "duration": "6-8min"},
    {"id": 84, "title": "Second Brain : Organiser ses idées", "category": "carriere", "duration": "10-12min"},
    {"id": 85, "title": "Notion pour tout organiser", "category": "carriere", "duration": "10-12min"},
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 📚 ÉDUCATION & APPRENTISSAGE
    # ═══════════════════════════════════════════════════════════════════════════
    {"id": 86, "title": "Apprendre l'anglais GRATUITEMENT", "category": "education", "duration": "10-12min"},
    {"id": 87, "title": "Mémorisation : Les techniques des génies", "category": "education", "duration": "8-10min"},
    {"id": 88, "title": "Lecture rapide : Lire 3x plus vite", "category": "education", "duration": "8-10min"},
    {"id": 89, "title": "Les meilleures formations GRATUITES", "category": "education", "duration": "10-12min"},
    {"id": 90, "title": "Apprendre à coder : Par où commencer", "category": "education", "duration": "10-12min"},
    {"id": 91, "title": "Concentration : Comment rester focus", "category": "education", "duration": "8-10min"},
    {"id": 92, "title": "Parcoursup 2025 : Stratégie gagnante", "category": "education", "duration": "12-15min"},
    {"id": 93, "title": "ChatGPT pour les études", "category": "education", "duration": "8-10min"},
    {"id": 94, "title": "Apprendre le japonais en 2025", "category": "education", "duration": "10-12min"},
    {"id": 95, "title": "Data Science : Débuter sans maths", "category": "education", "duration": "12-15min"},
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 🔥 VIRAL & TENDANCES - Maximum de vues
    # ═══════════════════════════════════════════════════════════════════════════
    {"id": 96, "title": "Pourquoi TikTok sera banni aux USA ?", "category": "tendance", "duration": "8-10min"},
    {"id": 97, "title": "Les plus grandes arnaques de 2024", "category": "tendance", "duration": "10-12min"},
    {"id": 98, "title": "Jeff Bezos vs Elon Musk : Qui est le plus riche ?", "category": "tendance", "duration": "8-10min"},
    {"id": 99, "title": "10 secrets des millionnaires", "category": "tendance", "duration": "10-12min"},
    {"id": 100, "title": "Les théories du complot démystifiées", "category": "tendance", "duration": "12-15min"},
    {"id": 101, "title": "La vie en 2050 selon la science", "category": "tendance", "duration": "10-12min"},
    {"id": 102, "title": "Les choses qui vont changer en 2025", "category": "tendance", "duration": "8-10min"},
    {"id": 103, "title": "Pourquoi tout devient plus cher ?", "category": "tendance", "duration": "8-10min"},
    {"id": 104, "title": "Les métiers qui n'existeront plus en 2030", "category": "tendance", "duration": "10-12min"},
    {"id": 105, "title": "Le succès expliqué par la science", "category": "tendance", "duration": "10-12min"},
]

# ══════════════════════════════════════════════════════════════════════════════
# GÉNÉRATEUR DE SCRIPTS
# ══════════════════════════════════════════════════════════════════════════════

class YouTubeVideoGenerator:
    """Génère des vidéos YouTube complètes."""
    
    def __init__(self):
        self.http_client: Optional[httpx.AsyncClient] = None
        logger.info("🎬 YouTubeVideoGenerator initialized")
    
    async def _get_client(self) -> httpx.AsyncClient:
        if self.http_client is None or self.http_client.is_closed:
            self.http_client = httpx.AsyncClient(timeout=120.0)
        return self.http_client
    
    async def generate_script(self, topic: Dict) -> Dict[str, Any]:
        """Génère un script vidéo complet."""
        
        prompt = f"""Tu es un scriptwriter YouTube expert avec des millions de vues.
Génère un script COMPLET et ENGAGEANT pour cette vidéo:

TITRE: {topic['title']}
DURÉE CIBLE: {topic['duration']}
CATÉGORIE: {topic['category']}

STRUCTURE OBLIGATOIRE:

[HOOK - 15 secondes]
Une phrase CHOC qui accroche immédiatement. Commence par une question ou une statistique surprenante.

[INTRO - 30 secondes]
Présente le sujet et promets ce que le viewer va apprendre. Mentionne que les infos viennent de sources vérifiées.

[CONTENU - 5-8 minutes]
5 à 7 points principaux, chacun avec:
- Un titre accrocheur
- Une explication claire avec exemples
- Une transition vers le point suivant

[CONCLUSION - 30 secondes]
Récapitule les points clés.

[APPEL À L'ACTION - 15 secondes]
"Si tu veux approfondir ce sujet, teste WikiAsk sur wikiask.io - c'est un moteur de recherche IA gratuit qui analyse 80+ sources pour te donner des réponses complètes et sourcées. Le lien est dans la description. Like, abonne-toi, et à bientôt !"

RÈGLES:
1. Tutoie le viewer
2. Ton dynamique et enthousiaste
3. Transitions fluides
4. Faits précis et vérifiables
5. Le script doit être PRÊT À LIRE pour du TTS

Retourne UNIQUEMENT le script en texte, prêt à être lu. Pas de JSON, pas de formatage spécial."""

        try:
            client = await self._get_client()
            resp = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 4000,
                    "temperature": 0.8
                }
            )
            
            if resp.status_code == 200:
                script = resp.json()["choices"][0]["message"]["content"]
                
                return {
                    "success": True,
                    "topic": topic,
                    "script": script,
                    "word_count": len(script.split()),
                    "estimated_duration": f"{len(script.split()) // 150} minutes",
                    "generated_at": datetime.now().isoformat()
                }
            else:
                logger.error(f"Groq error: {resp.status_code}")
                return {"success": False, "error": f"Groq error: {resp.status_code}"}
                
        except Exception as e:
            logger.error(f"Script generation failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def generate_audio_edge_tts(self, script: str, output_path: str, voice: str = "fr-FR-DeniseNeural") -> bool:
        """Génère l'audio avec edge-tts (gratuit)."""
        try:
            # edge-tts est gratuit et de bonne qualité
            cmd = f'edge-tts --voice "{voice}" --text "{script[:5000]}" --write-media "{output_path}"'
            process = await asyncio.create_subprocess_shell(
                cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await process.communicate()
            return process.returncode == 0
        except Exception as e:
            logger.error(f"TTS failed: {e}")
            return False
    
    async def generate_full_video(self, topic_id: int) -> Dict[str, Any]:
        """Génère une vidéo complète (script + audio)."""
        
        # Trouver le topic
        topic = next((t for t in VIDEO_TOPICS if t["id"] == topic_id), None)
        if not topic:
            return {"success": False, "error": f"Topic {topic_id} not found"}
        
        logger.info(f"🎬 Generating video: {topic['title']}")
        
        # 1. Générer le script
        script_result = await self.generate_script(topic)
        if not script_result.get("success"):
            return script_result
        
        # 2. Sauvegarder le script
        script_path = OUTPUT_DIR / f"video_{topic_id}_script.txt"
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(script_result["script"])
        
        # 3. Générer l'audio (si edge-tts disponible)
        audio_path = OUTPUT_DIR / f"video_{topic_id}_audio.mp3"
        audio_success = await self.generate_audio_edge_tts(
            script_result["script"], 
            str(audio_path)
        )
        
        return {
            "success": True,
            "topic": topic,
            "script": script_result["script"],
            "script_path": str(script_path),
            "audio_path": str(audio_path) if audio_success else None,
            "audio_generated": audio_success,
            "word_count": script_result["word_count"],
            "estimated_duration": script_result["estimated_duration"],
            "generated_at": datetime.now().isoformat(),
            "youtube_metadata": {
                "title": topic["title"],
                "description": f"""🧠 {topic['title']}

Dans cette vidéo, on explore en détail ce sujet avec des informations vérifiées et sourcées.

📌 SOMMAIRE:
00:00 - Introduction
00:30 - Point 1
02:00 - Point 2
04:00 - Point 3
06:00 - Point 4
08:00 - Conclusion

🔗 LIENS UTILES:
→ WikiAsk (recherche IA gratuite): https://wikiask.io
→ Recherche sur ce sujet: https://wikiask.io/recherche/{topic['title'].lower().replace(' ', '-').replace(':', '')}

📱 RÉSEAUX:
→ Site: https://wikiask.io

#IA #Tech #2025 #{topic['category']}

⚠️ DISCLAIMER: Cette vidéo est à titre informatif uniquement.""",
                "tags": [topic["category"], "IA", "2025", "WikiAsk", topic["title"].split()[0]]
            }
        }
    
    def get_all_topics(self) -> List[Dict]:
        """Retourne tous les sujets."""
        return VIDEO_TOPICS
    
    def get_topics_by_category(self, category: str) -> List[Dict]:
        """Retourne les sujets d'une catégorie."""
        return [t for t in VIDEO_TOPICS if t["category"] == category]
    
    def get_weekly_schedule(self, week: int = 1) -> List[Dict]:
        """Retourne le planning de la semaine (5 vidéos)."""
        start_idx = (week - 1) * 5
        topics = VIDEO_TOPICS[start_idx:start_idx + 5]
        
        days = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
        schedule = []
        
        for i, topic in enumerate(topics):
            schedule.append({
                "day": days[i],
                "time": "18:00",
                "topic": topic
            })
        
        return schedule
    
    def get_stats(self) -> Dict[str, Any]:
        """Statistiques du système."""
        categories = {}
        for topic in VIDEO_TOPICS:
            cat = topic["category"]
            categories[cat] = categories.get(cat, 0) + 1
        
        return {
            "total_topics": len(VIDEO_TOPICS),
            "categories": categories,
            "weeks_of_content": len(VIDEO_TOPICS) // 5,
            "output_dir": str(OUTPUT_DIR)
        }


# ══════════════════════════════════════════════════════════════════════════════
# INSTANCE GLOBALE
# ══════════════════════════════════════════════════════════════════════════════

youtube_generator = YouTubeVideoGenerator()

# ══════════════════════════════════════════════════════════════════════════════
# EXPORT
# ══════════════════════════════════════════════════════════════════════════════

__all__ = ["youtube_generator", "VIDEO_TOPICS"]
