# -*- coding: utf-8 -*-
"""
🎬 WIKIASK ULTIMATE VIDEO GENERATOR
==================================
Génération vidéo 100% IA : Script IA + Images IA (SDXL/Flux) + Voix IA + Montage Pro
"""

import os
import asyncio
import httpx
import json
import subprocess
import random
from pathlib import Path

# Config
HF_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN")
GROQ_KEY = os.getenv("GROQ_API_KEY")

VIDEO_DIR = Path("d:/moteur israelien/ultimate_videos")
TEMP_DIR = Path("d:/moteur israelien/temp_ultimate")
VIDEO_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

# Modèle Image (Gratuit via HF Inference API - Le plus fiable)
HF_MODEL = "runwayml/stable-diffusion-v1-5" 

VIDEOS_TO_MAKE = [
    {"id": 1, "topic": "Les plus beaux endroits du monde en 2100 (Futuriste)", "style": "photorealistic, futuristic, 8k, cinematic lighting"},
    {"id": 2, "topic": "La vie sur Mars : Colonie humaine", "style": "sci-fi, mars landscape, colony, 8k, detailed"},
    {"id": 3, "topic": "Cyberpunk 2077 Real Life", "style": "cyberpunk, neon city, rain, night, futuristic"},
]

async def generate_script_and_prompts(topic):
    """Génère script + prompts images via Groq."""
    print(f"📝 Génération script pour : {topic}...")
    
    prompt = f"""Tu es un réalisateur vidéo IA. Pour le sujet "{topic}", génère un JSON strict avec cette structure:
{{
  "title": "Titre Accrocheur",
  "scenes": [
    {{
      "text": "Texte narratif pour cette scène (1-2 phrases)",
      "image_prompt": "Description visuelle précise pour générer l'image (en anglais)"
    }},
    ... (génère 5 scènes captivantes)
  ]
}}
Réponds UNIQUEMENT le JSON."""

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}"},
            json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}], "temperature": 0.7}
        )
    try:
        content = resp.json()["choices"][0]["message"]["content"]
        # Nettoyage bourrin pour trouver le JSON
        start = content.find('{')
        end = content.rfind('}') + 1
        if start != -1 and end != -1:
            json_str = content[start:end]
            return json.loads(json_str)
        return json.loads(content) # Fallback
    except Exception as e:
        print(f"❌ Erreur Parsing JSON: {e}")
        # Fallback manuel si l'IA déconne
        return {
            "title": topic,
            "scenes": [
                {"text": f"Voici une vision incroyable de {topic}.", "image_prompt": f"photorealistic {topic}, cinematic, 8k"},
                {"text": "Regardez ces détails futuristes époustouflants.", "image_prompt": f"detailed feature of {topic}, futuristic, sci-fi"},
                {"text": "L'avenir nous réserve des surprises inattendues.", "image_prompt": f"wide angle view of {topic}, atmospheric lighting"}
            ]
        }

# Modèle Image (SOTA 2025 - Qualité Max)
HF_MODEL = "black-forest-labs/FLUX.1-schnell" # Ou "black-forest-labs/FLUX.1-dev"

async def generate_image_hf(prompt, style, index):
    """Génère une image via Hugging Face Inference API (FLUX.1)."""
    # Prompt optimisé pour Flux
    full_prompt = f"{prompt}, {style}, 8k, photorealistic, cinematic lighting, ultra detailed"
    print(f"🎨 Génération FLUX {index}: {prompt[:30]}...")
    
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    payload = {"inputs": full_prompt}
    
    async with httpx.AsyncClient(timeout=120) as client:
        try:
            resp = await client.post(
                f"https://api-inference.huggingface.co/models/{HF_MODEL}",
                headers=headers,
                json=payload
            )
            
            if resp.status_code == 200:
                path = TEMP_DIR / f"image_{index}.jpg"
                with open(path, "wb") as f:
                    f.write(resp.content)
                return path
            else:
                print(f"❌ Erreur HF Flux ({resp.status_code}): {resp.text[:100]}")
                # Fallback sur Pollinations si Flux échoue (quota/erreur)
                print("   ⚠️ Bascule sur secours (Pollinations HQ)...")
                return await generate_image_pollinations(prompt, style, index)
                
        except Exception as e:
            print(f"❌ Exception HF: {e}")
            return None

async def generate_image_pollinations(prompt, style, index):
    """Fallback Pollinations avec paramètres HD."""
    clean_prompt = f"{prompt} {style} 4k highly detailed".replace(" ", "%20")
    # Force HD et Seed aléatoire
    url = f"https://image.pollinations.ai/prompt/{clean_prompt}?width=1920&height=1080&nologo=true&seed={random.randint(0, 9999)}"
    async with httpx.AsyncClient() as client:
        r = await client.get(url, timeout=60)
        if r.status_code == 200:
            path = TEMP_DIR / f"image_{index}.jpg"
            with open(path, "wb") as f: f.write(r.content)
            return path
    return None

async def generate_audio_segment(text, index):
    """Génère l'audio pour une scène."""
    path = TEMP_DIR / f"audio_{index}.mp3"
    
    # Nettoyage texte
    clean_text = text.replace('"', '').replace("'", "")
    
    cmd = f'edge-tts --voice "fr-FR-HenriNeural" --text "{clean_text}" --write-media "{path}"'
    subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return path

async def create_scene_video(image_path, audio_path, index):
    """Crée une mini-vidéo pour la scène avec effet zoom."""
    output = TEMP_DIR / f"scene_{index}.mp4"
    
    # Durée audio
    probe = subprocess.run(f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{audio_path}"', shell=True, capture_output=True, text=True)
    try:
        duration = float(probe.stdout.strip()) + 0.5 # +0.5s marge
    except:
        duration = 5
        
    # Zoom Effect + Mouvement
    zoom_cmd = f"zoompan=z='min(zoom+0.0015,1.5)':d={int(duration*25)}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1280x720"
    
    cmd = (
        f'ffmpeg -y -loop 1 -i "{image_path}" -i "{audio_path}" '
        f'-vf "{zoom_cmd},fade=t=in:st=0:d=1,fade=t=out:st={duration-1}:d=1" '
        f'-c:v libx264 -t {duration} -pix_fmt yuv420p -shortest "{output}"'
    )
    subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output

async def produce_video(video_def):
    """Orchestre la production complète."""
    print(f"\n🎬 PRODUCTION DÉMARRÉE: {video_def['topic']}")
    
    # 1. Script
    script_data = await generate_script_and_prompts(video_def['topic'])
    print(f"📝 Script: {script_data['title']}")
    
    scene_videos = []
    
    for i, scene in enumerate(script_data["scenes"]):
        # 2. Image
        img_path = await generate_image_hf(scene["image_prompt"], video_def["style"], i)
        if not img_path: continue
        
        # 3. Audio
        audio_path = await generate_audio_segment(scene["text"], i)
        
        # 4. Assemblage Scène
        scene_vid = await create_scene_video(img_path, audio_path, i)
        scene_videos.append(scene_vid)
        
        # Pause anti-spam API
        await asyncio.sleep(2)
        
    # 5. Montage Final
    print("⚙️ Assemblage final...")
    with open(TEMP_DIR / "concat_list.txt", "w") as f:
        for vid in scene_videos:
            f.write(f"file '{str(vid).replace(os.sep, '/')}'\n")
            
    final_path = VIDEO_DIR / f"ULTIMATE_{video_def['id']}.mp4"
    
    cmd = (
        f'ffmpeg -y -f concat -safe 0 -i "{TEMP_DIR}/concat_list.txt" '
        f'-c copy "{final_path}"'
    )
    subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    print(f"🎉 VIDÉO TERMINÉE: {final_path}")
    return final_path

async def main():
    print("="*60)
    print("🤖 WIKIASK AI VIDEO FACTORY")
    print("="*60)
    
    # Produire la 1ere vidéo pour test
    await produce_video(VIDEOS_TO_MAKE[0])

if __name__ == "__main__":
    asyncio.run(main())
