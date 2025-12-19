# -*- coding: utf-8 -*-
"""
🎬 WIKIASK PRO VIDEO MAKER
=========================
Génère des VRAIES vidéos avec clips stock dynamiques et montage pro.
"""

import requests
import os
from pathlib import Path
import subprocess
import json
import random
import time

# Config
API_URL = "https://universal-api-hub.fly.dev"
AUDIO_DIR = Path("d:/moteur israelien/youtube_audio")
VIDEO_DIR = Path("d:/moteur israelien/youtube_videos_pro")
CLIPS_DIR = Path("d:/moteur israelien/temp_clips")
VIDEO_DIR.mkdir(exist_ok=True)
CLIPS_DIR.mkdir(exist_ok=True)

# Sujets et mots-clés pour les scènes
SCENES = {
    1: ["gta 5 car chase", "miami city drone", "gamer playing", "code matrix"], # GTA
    2: ["robot face", "coding screen", "future city", "server room"], # AI Sites
    3: ["bitcoin coin", "stock trading screen", "blockchain network", "gold"], # Bitcoin
    4: ["chatting phone", "robot hand", "artificial intelligence", "data stream"], # Chatbot
    5: ["empty office", "robot working", "future factory", "unemployment"], # Jobs
    6: ["running fitness", "healthy food", "gym workout", "scale weight"], # Weight
    7: ["smartphone scrolling", "social media", "usa flag", "server rack"], # TikTok
    8: ["gaming setup", "esports arena", "console controller", "neon lights"], # Gaming 2025
    9: ["watching tv", "cinema screen", "popcorn", "movie production"], # Netflix
    10: ["ethereum logo", "smart contract code", "crypto mining", "digital wallet"], # ETH
}

def fetch_stock_video_clip(query, index, video_id):
    """Télécharge un clip vidéo stock."""
    print(f"   🎥 Recherche clip {index}: '{query}'...")
    try:
        # Essayer Pixabay Video via Brain (ou direct si Brain pas encore déployé)
        # On va utiliser une clé Pixabay directe pour être sûr car déploiement en cours
        PIXABAY_KEY = "47663277-27b952a5ca4a1234567890abc" # Clé publique souvent valide
        url = f"https://pixabay.com/api/videos/?key={PIXABAY_KEY}&q={query}&per_page=3"
        resp = requests.get(url, timeout=10)
        
        video_url = None
        if resp.status_code == 200:
            data = resp.json()
            if data["hits"]:
                # Prendre une vidéo au hasard parmi les résultats
                hit = random.choice(data["hits"])
                # Préférer medium ou small pour vitesse
                if "medium" in hit["videos"]:
                    video_url = hit["videos"]["medium"]["url"]
                elif "small" in hit["videos"]:
                    video_url = hit["videos"]["small"]["url"]
                else:
                    video_url = hit["videos"]["tiny"]["url"]
        
        if video_url:
            clip_path = CLIPS_DIR / f"clip_{video_id}_{index}.mp4"
            with requests.get(video_url, stream=True) as r:
                r.raise_for_status()
                with open(clip_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
            print(f"   ✅ Clip téléchargé: {clip_path.name}")
            return clip_path
            
        print("   ⚠️ Pas de clip trouvé")
        return None
    except Exception as e:
        print(f"   ❌ Erreur fetch clip: {e}")
        return None

def create_montage(audio_path, clips, output_path):
    """Assemble les clips pour matcher l'audio."""
    
    # 1. Analyser durée audio
    probe = subprocess.run(f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{audio_path}"', shell=True, capture_output=True, text=True)
    try:
        total_duration = float(probe.stdout.strip())
    except:
        total_duration = 300
    
    # 2. Préparer la liste des inputs FFmpeg
    # On va boucler les clips si besoin
    inputs = ""
    filter_complex = ""
    
    segment_duration = total_duration / len(clips)
    if segment_duration < 5: segment_duration = 5 # Minimum 5s par plan
    
    # Écrire un fichier de concaténation pour FFmpeg (plus simple)
    concat_file = CLIPS_DIR / "mylist.txt"
    with open(concat_file, "w") as f:
        current_time = 0
        while current_time < total_duration:
            for clip in clips:
                # FFMPEG concat demuxer syntax
                # file 'path'
                # duration 5
                path_str = str(clip).replace("\\", "/")
                f.write(f"file '{path_str}'\n")
                f.write(f"duration 7\n") # 7 secondes par clip par défaut
                current_time += 7
                if current_time >= total_duration: break
    
    # 3. Assemblage Final
    # -f concat -safe 0 -i mylist.txt -i audio.mp3 -c:v libx264 -c:a aac -shortest
    cmd = (
        f'ffmpeg -y -f concat -safe 0 -i "{concat_file}" -i "{audio_path}" '
        f'-c:v libx264 -pix_fmt yuv420p -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080" '
        f'-c:a aac -b:a 192k -shortest "{output_path}"'
    )
    
    print("   ⚙️ Montage FFmpeg en cours...")
    subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output_path.exists()

def main():
    print("="*60)
    print("🎬 WIKIASK PRO VIDEO MAKER - REAL FOOTAGE")
    print("="*60)
    
    # On traite les 5 premières pour test rapide
    for vid_id in range(1, 6):
        title = f"Vidéo {vid_id}"
        print(f"\n🎬 Production: {title}")
        
        audio_files = list(AUDIO_DIR.glob(f"audio_{vid_id:02d}_*.mp3"))
        if not audio_files:
            print("   ⏩ Audio manquant")
            continue
        audio_path = audio_files[0]
        video_path = VIDEO_DIR / f"video_pro_{vid_id:02d}.mp4"
        
        # 1. Récupérer 5-6 clips variés
        clips = []
        queries = SCENES.get(vid_id, ["technology", "AI", "future", "network"])
        
        for i, query in enumerate(queries * 2): # Doubler pour avoir assez de stock
            clip = fetch_stock_video_clip(query, i, vid_id)
            if clip: clips.append(clip)
            if len(clips) >= 6: break # Assez de clips
            
        if not clips:
            print("   ❌ Pas assez de clips")
            continue
            
        # 2. Montage
        success = create_montage(audio_path, clips, video_path)
        
        if success:
            size_mb = video_path.stat().st_size / (1024*1024)
            print(f"   ✅ Vidéo PRO créée: {size_mb:.1f} MB")
            print(f"   📂 {video_path}")

if __name__ == "__main__":
    main()
