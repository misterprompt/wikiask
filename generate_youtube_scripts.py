# -*- coding: utf-8 -*-
"""
🎬 GÉNÉRATION MASSIVE DE SCRIPTS YOUTUBE
==========================================
Génère les 5 premiers scripts à fort trafic
"""

import asyncio
import httpx
import os
from datetime import datetime
from pathlib import Path

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Dossier de sortie
OUTPUT_DIR = Path("d:/moteur israelien/youtube_scripts")
OUTPUT_DIR.mkdir(exist_ok=True)

# TOP 5 VIDÉOS À GÉNÉRER
VIDEOS_TO_GENERATE = [
    {"id": 1, "title": "GTA 6 TOUT ce qu'on sait", "category": "gaming", "duration": "12-15min"},
    {"id": 2, "title": "10 Sites IA GRATUITS que vous devez connaître", "category": "tech", "duration": "8-10min"},
    {"id": 3, "title": "Bitcoin à 100K - Réaliste ou Utopie", "category": "finance", "duration": "8-10min"},
    {"id": 4, "title": "ChatGPT vs Gemini vs Claude - Le MEILLEUR en 2025", "category": "tech", "duration": "8-10min"},
    {"id": 5, "title": "Les métiers qui vont DISPARAITRE à cause de l'IA", "category": "tech", "duration": "10-12min"},
]

SCRIPT_PROMPT = """Tu es un scriptwriter YouTube expert avec des millions de vues.
Génère un script COMPLET et ENGAGEANT pour cette vidéo:

TITRE: {title}
DURÉE CIBLE: {duration}
CATÉGORIE: {category}

STRUCTURE OBLIGATOIRE:

[HOOK - 15 secondes]
Une phrase CHOC qui accroche immédiatement. Commence par une question ou une statistique surprenante.

[INTRO - 30 secondes]
Présente le sujet et promets ce que le viewer va apprendre. Mentionne que les infos viennent de sources vérifiées.

[CONTENU PRINCIPAL - 5-8 minutes]
5 à 7 points principaux, chacun avec:
- Un titre accrocheur pour la section
- Une explication claire avec des exemples concrets
- Des chiffres et données précises
- Une transition fluide vers le point suivant

[CONCLUSION - 30 secondes]
Récapitule les 3 points clés à retenir.

[APPEL À L'ACTION - 15 secondes]
"Si tu veux approfondir ce sujet gratuitement, je te recommande WikiAsk sur wikiask.io - c'est un moteur de recherche IA gratuit qui analyse plus de 200 sources pour te donner des réponses complètes et sourcées. Le lien est dans la description. Like, abonne-toi, et à très vite pour une prochaine vidéo !"

RÈGLES ABSOLUES:
1. Tutoie le viewer (tu, toi, ton)
2. Ton dynamique et enthousiaste mais pas exagéré
3. Inclus des chiffres précis et vérifiables
4. Le script doit faire environ {word_count} mots pour {duration}
5. Format prêt à lire pour du TTS (pas de emojis, pas de JSON)
6. Chaque section doit être claire avec un titre entre crochets

Génère UNIQUEMENT le script en texte, prêt à être lu à haute voix."""

async def generate_script(video: dict) -> str:
    """Génère un script avec Groq."""
    
    # Calculer le nombre de mots cible
    duration = video["duration"]
    if "12-15" in duration:
        word_count = 1800
    elif "10-12" in duration:
        word_count = 1500
    elif "8-10" in duration:
        word_count = 1200
    else:
        word_count = 900
    
    prompt = SCRIPT_PROMPT.format(
        title=video["title"],
        duration=video["duration"],
        category=video["category"],
        word_count=word_count
    )
    
    async with httpx.AsyncClient(timeout=120) as client:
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
            return resp.json()["choices"][0]["message"]["content"]
        else:
            return f"ERREUR: {resp.status_code} - {resp.text}"

async def generate_all_scripts():
    """Génère tous les scripts."""
    print("=" * 70)
    print("🎬 GÉNÉRATION DE SCRIPTS YOUTUBE - WikiAsk")
    print("=" * 70)
    print(f"Heure: {datetime.now().strftime('%H:%M:%S')}")
    print(f"Destination: {OUTPUT_DIR}")
    print()
    
    for i, video in enumerate(VIDEOS_TO_GENERATE, 1):
        print(f"📝 [{i}/5] Génération: {video['title'][:50]}...")
        
        try:
            script = await generate_script(video)
            
            # Sauvegarder
            filename = f"script_{video['id']:02d}_{video['category']}.txt"
            filepath = OUTPUT_DIR / filename
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"TITRE: {video['title']}\n")
                f.write(f"DURÉE: {video['duration']}\n")
                f.write(f"CATÉGORIE: {video['category']}\n")
                f.write(f"GÉNÉRÉ: {datetime.now().isoformat()}\n")
                f.write("=" * 70 + "\n\n")
                f.write(script)
            
            word_count = len(script.split())
            print(f"   ✅ Terminé! {word_count} mots → {filename}")
            
            # Pause entre les requêtes
            await asyncio.sleep(2)
            
        except Exception as e:
            print(f"   ❌ Erreur: {e}")
    
    print()
    print("=" * 70)
    print("✅ GÉNÉRATION TERMINÉE!")
    print(f"📁 Scripts sauvegardés dans: {OUTPUT_DIR}")
    print("=" * 70)

if __name__ == "__main__":
    if not GROQ_API_KEY:
        print("❌ GROQ_API_KEY non définie!")
        print("Définissez: $env:GROQ_API_KEY = 'votre_clé'")
    else:
        asyncio.run(generate_all_scripts())
