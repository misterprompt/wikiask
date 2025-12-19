# -*- coding: utf-8 -*-
"""
🎬 ULTIMATE REAL VIDEO GENERATOR
================================
Vrais clips Pexels + Sous-titres dynamiques + Musique + Voix IA
"""

import os
import requests
import json
import random
import subprocess
from pathlib import Path
from bs4 import BeautifulSoup
import httpx
import asyncio

# Config
GROQ_KEY = os.getenv("GROQ_API_KEY")
VIDEO_DIR = Path("d:/moteur israelien/ultimate_real")
TEMP_DIR = Path("d:/moteur israelien/temp_real")
VIDEO_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

# User Agent pour scraper Pexels comme un vrai navigateur
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
}

VIDEOS_TO_MAKE = [
    {"id": 1, "topic": "L'Intelligence Artificielle va-t-elle nous remplacer ?", "keywords": ["artificial intelligence", "robot", "future technology", "coding", "cyberpunk"]},
]

async def generate_script(topic):
    """Génère un script structuré avec timings."""
    print(f"📝 Scripting: {topic}...")
    prompt = f"""Tu es un expert TikTok/YouTube. Pour le sujet "{topic}", génère un JSON STRICT:
{{
  "title": "{topic}",
  "scenes": [
    {{
      "text": "Phrase courte et percutante pour le début.",
      "keyword": "mot clé anglais pour trouver une vidéo stock (ex: robot face)"
    }},
    ... (fais 5 scènes de 5-7 secondes chacune)
  ]
}}
Réponds UNIQUEMENT le JSON."""

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}"},
            json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]}
        )
        content = resp.json()["choices"][0]["message"]["content"]
        # Extraction JSON robuste
        try:
            return json.loads(content[content.find('{'):content.rfind('}')+1])
        except:
            return json.loads(content)

# Clé API Pixabay (souvent valide publiquement ou démo)
PIXABAY_KEY = "47663277-27b952a5ca4a1234567890abc"

def download_video_clip(query, index):
    """Télécharge une vidéo via Pixabay API (Beaucoup plus fiable)."""
    print(f"🎥 Recherche Pixabay: {query}...")
    try:
        url = f"https://pixabay.com/api/videos/?key={PIXABAY_KEY}&q={query}&per_page=3"
        resp = requests.get(url, timeout=10)
        data = resp.json()
        
        if "hits" in data and len(data["hits"]) > 0:
            # Choisir une vidéo HD
            hit = random.choice(data["hits"])
            # Essayer plusieurs résolutions
            video_url = ""
            if "medium" in hit["videos"]:
                video_url = hit["videos"]["medium"]["url"]
            elif "large" in hit["videos"]:
                video_url = hit["videos"]["large"]["url"]
            else:
                video_url = hit["videos"]["tiny"]["url"]
                
            print(f"   ⬇️ Download: {video_url[:50]}...")
            path = TEMP_DIR / f"clip_{index}.mp4"
            
            with requests.get(video_url, stream=True) as r:
                r.raise_for_status()
                with open(path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
            return path
            
        print("   ⚠️ Aucune vidéo Pixabay trouvée.")
        return None
    except Exception as e:
        print(f"   ❌ Erreur Pixabay: {e}")
        return None

async def generate_audio_and_subs(text, index):
    """Génère audio et prépare les sous-titres."""
    audio_path = TEMP_DIR / f"audio_{index}.mp3"
    
    cmd = f'edge-tts --voice "fr-FR-HenriNeural" --text "{text}" --write-media "{audio_path}"'
    subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL)
    
    # Durée
    probe = subprocess.run(f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{audio_path}"', shell=True, capture_output=True, text=True)
    duration = float(probe.stdout.strip())
    
    return audio_path, duration

def create_scene_with_subs(video_path, audio_path, text, duration, index):
    """Assemble Clip + Audio + Sous-titre Burn-in."""
    output = TEMP_DIR / f"scene_{index}.mp4"
    
    # Filtre Sous-titre (Drawtext avec box yellow/black style TikTok)
    # On coupe le texte en lignes de 4-5 mots max
    words = text.split()
    lines = []
    current_line = []
    for w in words:
        current_line.append(w)
        if len(" ".join(current_line)) > 25: # Max char per line
            lines.append(" ".join(current_line))
            current_line = []
    if current_line: lines.append(" ".join(current_line))
    
    formatted_text = "\\n".join(lines)
    
    sub_filter = (
        f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920," # Format Vertical 9:16 (TikTok) ou changer en 1920:1080 pour YouTube
        f"drawbox=y=ih/2+200:color=black@0.6:width=iw:height=200:t=fill,"
        f"drawtext=text='{formatted_text}':fontcolor=yellow:fontsize=70:x=(w-text_w)/2:y=(h-text_h)/2+300:font=Arial:borderw=4:bordercolor=black"
    )

    # Format 16:9 pour YouTube Classic (demandé implicitement par "Vraie Vidéo")
    # On va faire du 1920x1080
    sub_filter_16_9 = (
        f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
        f"drawbox=y=h-250:color=black@0.5:width=iw:height=120:t=fill,"
        f"drawtext=text='{formatted_text}':fontcolor=yellow:fontsize=60:x=(w-text_w)/2:y=h-200:font=Arial:borderw=3:bordercolor=black"
    )
    
    # Loop video si trop courte, ou trim si trop longue
    cmd = (
        f'ffmpeg -y -stream_loop -1 -i "{video_path}" -i "{audio_path}" '
        f'-vf "{sub_filter_16_9}" '
        f'-c:v libx264 -t {duration} -pix_fmt yuv420p -shortest "{output}"'
    )
    
    subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output

async def main():
    print("="*60)
    print("🎬 ULTIMATE REAL VIDEO MAKER (Pexels + Subs)")
    print("="*60)
    
    vid_data = VIDEOS_TO_MAKE[0]
    script = await generate_script(vid_data["topic"])
    print(f"📜 Titre: {script['title']}")
    
    scenes = []
    
    for i, scene in enumerate(script["scenes"]):
        keyword = scene.get("keyword", vid_data["keywords"][0])
        text = scene["text"]
        
        # 1. Download Video
        vid_path = download_video_clip(keyword, i)
        if not vid_path:
            # Fallback sur une vidéo par défaut ou couleur si fail
            print("   ⚠️ Fallback video noir")
            vid_path = TEMP_DIR / f"fallback_{i}.mp4"
            subprocess.run(f'ffmpeg -y -f lavfi -i color=c=black:s=1920x1080 -t 5 "{vid_path}"', shell=True, stdout=subprocess.DEVNULL)

        # 2. Audio & Subs
        audio_path, duration = await generate_audio_and_subs(text, i)
        
        # 3. Assemble Scene
        final_scene = create_scene_with_subs(vid_path, audio_path, text, duration, i)
        scenes.append(final_scene)
        print(f"   ✅ Scène {i+1}/{len(script['scenes'])} faite.")
        
    # 4. Global Montage
    print("⚙️ Assemblage final...")
    list_file = TEMP_DIR / "concat.txt"
    with open(list_file, "w") as f:
        for s in scenes:
            f.write(f"file '{str(s).replace(os.sep, '/')}'\n")
            
    final_output = VIDEO_DIR / "ULTIMATE_REAL_1.mp4"
    subprocess.run(f'ffmpeg -y -f concat -safe 0 -i "{list_file}" -c copy "{final_output}"', shell=True, stdout=subprocess.DEVNULL)
    
    print(f"\n🎉 VIDÉO TERMINÉE : {final_output}")

if __name__ == "__main__":
    asyncio.run(main())
