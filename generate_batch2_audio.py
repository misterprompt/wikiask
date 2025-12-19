# -*- coding: utf-8 -*-
"""
🎬 GÉNÉRATION MASSIVE BATCH 2 + AUDIO TTS
==========================================
5 nouveaux scripts + audio pour les 10 vidéos
"""

import asyncio
import httpx
import os
import subprocess
from datetime import datetime
from pathlib import Path

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Dossiers
SCRIPTS_DIR = Path("d:/moteur israelien/youtube_scripts")
AUDIO_DIR = Path("d:/moteur israelien/youtube_audio")
SCRIPTS_DIR.mkdir(exist_ok=True)
AUDIO_DIR.mkdir(exist_ok=True)

# BATCH 2 - 5 nouvelles vidéos
BATCH_2_VIDEOS = [
    {"id": 6, "title": "Perdre du poids - Ce qui marche VRAIMENT", "category": "sante", "duration": "10-12min"},
    {"id": 7, "title": "TikTok banni aux USA - Pourquoi et Quand", "category": "tendance", "duration": "8-10min"},
    {"id": 8, "title": "Les jeux les plus attendus de 2025", "category": "gaming", "duration": "10-12min"},
    {"id": 9, "title": "Meilleures séries Netflix 2025", "category": "entertainment", "duration": "8-10min"},
    {"id": 10, "title": "Solana vs Ethereum - Qui va gagner", "category": "finance", "duration": "8-10min"},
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
Présente le sujet et promets ce que le viewer va apprendre.

[CONTENU PRINCIPAL - 6-8 minutes]
6 à 8 points principaux détaillés avec chiffres et exemples.

[CONCLUSION - 30 secondes]
Récapitule les 3 points clés.

[APPEL À L'ACTION - 15 secondes]
"Si tu veux approfondir ce sujet gratuitement, teste WikiAsk sur wikiask.io - c'est un moteur de recherche IA gratuit qui analyse plus de 200 sources. Le lien est dans la description. Like, abonne-toi, et à très vite!"

RÈGLES:
1. Tutoie le viewer (tu, toi)
2. Ton dynamique et naturel
3. Chiffres précis et vérifiables
4. Environ {word_count} mots
5. Format prêt pour TTS (pas d'emojis)

Génère UNIQUEMENT le script texte."""

async def generate_script(video: dict) -> str:
    """Génère un script."""
    duration = video["duration"]
    word_count = 1500 if "10-12" in duration else 1200
    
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
        return f"ERREUR: {resp.status_code}"

def generate_audio_tts(script_path: Path, audio_path: Path, voice: str = "fr-FR-HenriNeural"):
    """Génère l'audio avec edge-tts."""
    try:
        # Lire le script
        with open(script_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Extraire le texte après les métadonnées
        lines = content.split("\n")
        script_start = 0
        for i, line in enumerate(lines):
            if line.startswith("====="):
                script_start = i + 1
                break
        
        script_text = "\n".join(lines[script_start:])
        
        # Nettoyer pour TTS
        script_text = script_text.replace("[", "").replace("]", "")
        script_text = script_text.replace("###", "")
        script_text = script_text.replace("**", "")
        
        # Limiter à 5000 caractères pour edge-tts
        if len(script_text) > 5000:
            script_text = script_text[:5000]
        
        # Sauvegarder temporairement
        temp_text = audio_path.parent / "temp_text.txt"
        with open(temp_text, "w", encoding="utf-8") as f:
            f.write(script_text)
        
        # Générer l'audio
        cmd = f'edge-tts --voice "{voice}" --file "{temp_text}" --write-media "{audio_path}"'
        result = subprocess.run(cmd, shell=True, capture_output=True, timeout=120)
        
        # Nettoyer
        if temp_text.exists():
            temp_text.unlink()
        
        return result.returncode == 0
    except Exception as e:
        print(f"   ❌ Erreur TTS: {e}")
        return False

async def main():
    """Génère scripts batch 2 + audio pour tous."""
    print("=" * 70)
    print("🎬 GÉNÉRATION BATCH 2 - Scripts + Audio TTS")
    print("=" * 70)
    print(f"Heure: {datetime.now().strftime('%H:%M:%S')}")
    print()
    
    # 1. GÉNÉRER BATCH 2 SCRIPTS
    print("📝 BATCH 2 - Génération de 5 nouveaux scripts...")
    print("-" * 50)
    
    for video in BATCH_2_VIDEOS:
        print(f"   Génération: {video['title'][:45]}...")
        
        try:
            script = await generate_script(video)
            
            filename = f"script_{video['id']:02d}_{video['category']}.txt"
            filepath = SCRIPTS_DIR / filename
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"TITRE: {video['title']}\n")
                f.write(f"DURÉE: {video['duration']}\n")
                f.write(f"CATÉGORIE: {video['category']}\n")
                f.write(f"GÉNÉRÉ: {datetime.now().isoformat()}\n")
                f.write("=" * 70 + "\n\n")
                f.write(script)
            
            print(f"   ✅ {filename} ({len(script.split())} mots)")
            await asyncio.sleep(2)
            
        except Exception as e:
            print(f"   ❌ Erreur: {e}")
    
    print()
    
    # 2. GÉNÉRER AUDIO TTS POUR TOUS
    print("🔊 GÉNÉRATION AUDIO TTS...")
    print("-" * 50)
    
    # Vérifier si edge-tts est installé
    try:
        subprocess.run("edge-tts --version", shell=True, capture_output=True)
        tts_available = True
    except:
        tts_available = False
        print("   ⚠️ edge-tts non installé, installation...")
        subprocess.run("pip install edge-tts", shell=True)
    
    # Générer audio pour tous les scripts
    scripts = list(SCRIPTS_DIR.glob("script_*.txt"))
    for script_path in scripts:
        audio_name = script_path.stem.replace("script_", "audio_") + ".mp3"
        audio_path = AUDIO_DIR / audio_name
        
        if audio_path.exists():
            print(f"   ⏭️ {audio_name} existe déjà")
            continue
        
        print(f"   🔊 Génération: {audio_name}...")
        success = generate_audio_tts(script_path, audio_path)
        if success:
            size_kb = audio_path.stat().st_size / 1024
            print(f"   ✅ {audio_name} ({size_kb:.0f} KB)")
        else:
            print(f"   ❌ Échec: {audio_name}")
    
    # RÉSUMÉ
    print()
    print("=" * 70)
    print("✅ GÉNÉRATION TERMINÉE!")
    print("=" * 70)
    print(f"📁 Scripts: {SCRIPTS_DIR}")
    print(f"🔊 Audio: {AUDIO_DIR}")
    
    scripts_count = len(list(SCRIPTS_DIR.glob("script_*.txt")))
    audio_count = len(list(AUDIO_DIR.glob("audio_*.mp3")))
    print(f"\n📊 Total: {scripts_count} scripts, {audio_count} audio")
    print()

if __name__ == "__main__":
    if not GROQ_API_KEY:
        print("❌ GROQ_API_KEY non définie!")
    else:
        asyncio.run(main())
