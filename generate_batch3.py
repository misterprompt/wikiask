# -*- coding: utf-8 -*-
"""
🎬 GÉNÉRATION BATCH 3 - 10 nouveaux scripts + audio
====================================================
Vidéos 11-20 pour content massif
"""

import asyncio
import httpx
import os
import subprocess
from datetime import datetime
from pathlib import Path

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

SCRIPTS_DIR = Path("d:/moteur israelien/youtube_scripts")
AUDIO_DIR = Path("d:/moteur israelien/youtube_audio")

# BATCH 3 - Vidéos 11-20
BATCH_3_VIDEOS = [
    {"id": 11, "title": "Investir en Bourse - Guide pour Débutants", "category": "finance", "duration": "12-15min"},
    {"id": 12, "title": "Jeûne intermittent - Guide COMPLET", "category": "sante", "duration": "10-12min"},
    {"id": 13, "title": "Voyager pas cher - Les astuces de pro", "category": "voyage", "duration": "10-12min"},
    {"id": 14, "title": "CV parfait - Le modèle qui marche", "category": "carriere", "duration": "8-10min"},
    {"id": 15, "title": "Apprendre anglais GRATUITEMENT", "category": "education", "duration": "10-12min"},
    {"id": 16, "title": "Agents IA autonomes - Le futur est là", "category": "tech", "duration": "10-12min"},
    {"id": 17, "title": "One Piece Netflix Saison 2 - Attentes", "category": "entertainment", "duration": "8-10min"},
    {"id": 18, "title": "PS5 vs Xbox - Lequel choisir en 2025", "category": "gaming", "duration": "10-12min"},
    {"id": 19, "title": "Dopamine detox - Vraiment efficace", "category": "sante", "duration": "8-10min"},
    {"id": 20, "title": "Les plus grandes arnaques de 2024", "category": "tendance", "duration": "10-12min"},
]

PROMPT = """Tu es un scriptwriter YouTube expert. Génère un script COMPLET:

TITRE: {title}
DURÉE: {duration}
CATÉGORIE: {category}

STRUCTURE:
[HOOK - 15s] Question ou stat surprenante
[INTRO - 30s] Présentation du sujet
[CONTENU - 6-8min] 6 points détaillés avec chiffres
[CONCLUSION - 30s] 3 points clés
[CTA - 15s] "Teste WikiAsk sur wikiask.io - moteur de recherche IA gratuit avec 200+ sources. Like et abonne-toi!"

RÈGLES: Tutoie, ton dynamique, ~{words} mots, prêt pour TTS."""

async def generate_script(video):
    words = 1800 if "12-15" in video["duration"] else 1500 if "10-12" in video["duration"] else 1200
    prompt = PROMPT.format(title=video["title"], duration=video["duration"], category=video["category"], words=words)
    
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
            json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}], "max_tokens": 4000, "temperature": 0.8}
        )
        return resp.json()["choices"][0]["message"]["content"] if resp.status_code == 200 else f"ERREUR {resp.status_code}"

def generate_audio(script_path, audio_path):
    try:
        with open(script_path, "r", encoding="utf-8") as f:
            content = f.read()
        lines = content.split("\n")
        start = next((i for i, l in enumerate(lines) if l.startswith("====")), 0) + 1
        text = "\n".join(lines[start:]).replace("[", "").replace("]", "").replace("###", "")[:5000]
        
        temp = audio_path.parent / "temp.txt"
        with open(temp, "w", encoding="utf-8") as f: f.write(text)
        subprocess.run(f'edge-tts --voice "fr-FR-HenriNeural" --file "{temp}" --write-media "{audio_path}"', shell=True, timeout=120)
        temp.unlink() if temp.exists() else None
        return audio_path.exists()
    except: return False

async def main():
    print("=" * 70)
    print("🎬 BATCH 3 - Vidéos 11-20 (Scripts + Audio)")
    print("=" * 70)
    
    for v in BATCH_3_VIDEOS:
        print(f"📝 [{v['id']}/20] {v['title'][:40]}...")
        script = await generate_script(v)
        
        path = SCRIPTS_DIR / f"script_{v['id']:02d}_{v['category']}.txt"
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"TITRE: {v['title']}\nDURÉE: {v['duration']}\nCATÉGORIE: {v['category']}\nGÉNÉRÉ: {datetime.now().isoformat()}\n{'='*70}\n\n{script}")
        
        audio_path = AUDIO_DIR / f"audio_{v['id']:02d}_{v['category']}.mp3"
        success = generate_audio(path, audio_path)
        status = f"✅ {len(script.split())} mots + audio" if success else f"✅ {len(script.split())} mots"
        print(f"   {status}")
        await asyncio.sleep(2)
    
    print("\n" + "=" * 70)
    print(f"✅ TERMINÉ! {len(list(SCRIPTS_DIR.glob('*.txt')))} scripts, {len(list(AUDIO_DIR.glob('*.mp3')))} audio")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main()) if GROQ_API_KEY else print("❌ GROQ_API_KEY manquante")
