# -*- coding: utf-8 -*-
"""
🎬 WIKIASK VIDEO ENHANCER V2 - REAL VISUALS
===========================================
Utilise le Cerveau pour récupérer de vraies images (Pexels, Pixabay, Unsplash)
"""

import requests
import os
from pathlib import Path
import subprocess
import json
import time
import random

# Configuration
API_URL = "https://universal-api-hub.fly.dev"
AUDIO_DIR = Path("d:/moteur israelien/youtube_audio")
VIDEO_DIR = Path("d:/moteur israelien/youtube_videos")
IMAGE_DIR = Path("d:/moteur israelien/youtube_images")
IMAGE_DIR.mkdir(exist_ok=True)

# S'assurer que le dossier vidéo existe
VIDEO_DIR.mkdir(exist_ok=True)

# Liste des vidéos avec requêtes visuelles précises
VIDEOS = [
    {"id": 1, "title": "GTA 6 Gaming", "query": "gta 5 city sunset video game", "api": "pexels"},
    {"id": 2, "title": "AI Tech", "query": "artificial intelligence robot futuristic", "api": "pixabay"},
    {"id": 3, "title": "Bitcoin", "query": "bitcoin crypto currency gold", "api": "pexels"},
    {"id": 4, "title": "Chatbot AI", "query": "technology computer code", "api": "pixabay"},
    {"id": 5, "title": "Future Jobs", "query": "office future business", "api": "pexels"},
    {"id": 6, "title": "Weight Loss", "query": "healthy food salad fitness", "api": "pexels"},
    {"id": 7, "title": "TikTok", "query": "smartphone social media scrolling", "api": "pexels"},
    {"id": 8, "title": "Gaming 2025", "query": "gamer playing console", "api": "pexels"},
    {"id": 9, "title": "Netflix", "query": "cinema popcorn watching tv", "api": "pexels"},
    {"id": 10, "title": "Ethereum", "query": "ethereum blockchain network", "api": "pixabay"},
    {"id": 11, "title": "Stock Market", "query": "stock market chart finance", "api": "pexels"},
    {"id": 12, "title": "Fasting", "query": "clock time health", "api": "pixabay"},
    {"id": 13, "title": "Travel", "query": "airplane window sky travel", "api": "pexels"},
    {"id": 14, "title": "CV Resume", "query": "job interview business meeting", "api": "pexels"},
    {"id": 15, "title": "English", "query": "london city bus", "api": "pexels"},
    {"id": 16, "title": "AI Agents", "query": "robot hand technology", "api": "pixabay"},
    {"id": 17, "title": "Anime", "query": "japan city night neon", "api": "pexels"},
    {"id": 18, "title": "PS5 Xbox", "query": "gamepad controllers", "api": "pexels"},
    {"id": 19, "title": "Dopamine", "query": "happy people running sun", "api": "pexels"},
    {"id": 20, "title": "Scam", "query": "hacker hood security", "api": "pixabay"},
]

def fetch_visual_from_brain(query, api_preference="pexels"):
    """Récupère une image via le Cerveau (Pexels, Pixabay, Unsplash)."""
    print(f"   🧠 Cerveau: Recherche '{query}' sur {api_preference}...")
    
    try:
        # 1. Tenter la recherche image spécifique
        # On peut utiliser le endpoint /brain/query avec le mot clé de l'API
        search_q = f"{api_preference} {query} high quality"
        resp = requests.get(f"{API_URL}/api/brain/query", params={"q": search_q, "lang": "en"}, timeout=15)
        
        image_url = None
        
        if resp.status_code == 200:
            data = resp.json()
            if "results" in data:
                # Filtrer pour trouver une vraie image
                for res in data["results"]:
                    # Vérifier si c'est une image directe
                    u = res.get("image", res.get("url", ""))
                    if "images.pexels.com" in u or "pixabay.com" in u or "unsplash.com" in u:
                        if ".jpg" in u or ".png" in u or "photo" in u:
                            image_url = u
                            break
        
        # 2. Si échec, fallback sur recherche image générique
        if not image_url:
            print("   ⚠️ Fallback recherche générique...")
            search_q = f"image {query}"
            resp = requests.get(f"{API_URL}/api/brain/query", params={"q": search_q}, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                for res in data.get("results", []):
                    u = res.get("image", res.get("url", ""))
                    if u.startswith("http"):
                        image_url = u
                        break

        # 3. Télécharger l'image
        if image_url:
            print(f"   🌍 Trouvé: {image_url[:60]}...")
            img_resp = requests.get(image_url, timeout=10)
            if img_resp.status_code == 200:
                return img_resp.content
        
        print("   ❌ Aucune image trouvée")
        return None

    except Exception as e:
        print(f"   ❌ Erreur API: {e}")
        return None

def create_enhanced_video(audio_path, image_path, video_path, title):
    """Crée une vidéo style YouTube Shorts/Video."""
    
    # Récupérer durée
    probe = subprocess.run(f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{audio_path}"', shell=True, capture_output=True, text=True)
    try:
        duration = float(probe.stdout.strip())
    except:
        duration = 300

    # Filtres FFmpeg:
    # 1. Scale image en 1080p avec crop (remplit l'écran)
    # 2. Ajout d'un zoom lent (effet Ken Burns)
    # 3. Vignette sombre pour lisibilité texte
    # 4. Titre centré
    
    zoom_effect = "zoompan=z='min(zoom+0.0005,1.2)':d=700:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
    
    filters = (
        f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
        f"{zoom_effect},"
        f"drawbox=color=black@0.4:t=fill,"  # Assombrir tout pour lisibilité
        f"drawtext=text='{title}':fontcolor=white:fontsize=70:x=(w-text_w)/2:y=(h-text_h)/2:font=Arial:shadowcolor=black:shadowx=2:shadowy=2"
    )
    
    # Si image absente, créer fond coloré
    input_opt = f'-loop 1 -i "{image_path}"' if image_path.exists() else '-f lavfi -i color=c=0x0f172a:s=1920x1080'
    
    cmd = (
        f'ffmpeg -y {input_opt} -i "{audio_path}" '
        f'-vf "{filters}" '
        f'-c:v libx264 -tune stillimage -c:a aac -b:a 192k -pix_fmt yuv420p '
        f'-t {duration} -shortest "{video_path}"'
    )
    
    subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return video_path.exists()

def main():
    print("="*60)
    print("🎨 WIKIASK VIDEO MAKER - AI ENHANCED")
    print("="*60)
    
    total_new = 0
    
    for v in VIDEOS:
        vid_id = v["id"]
        title_clean = v["title"]
        
        # Trouver l'audio
        audio_files = list(AUDIO_DIR.glob(f"audio_{vid_id:02d}_*.mp3"))
        if not audio_files:
            continue
        audio_path = audio_files[0]
        
        video_path = VIDEO_DIR / f"video_{vid_id:02d}.mp4"
        image_path = IMAGE_DIR / f"image_{vid_id:02d}.jpg"
        
        print(f"\n🎬 Traitement Vidéo {vid_id}: {title_clean}")
        
        # 1. Télécharger image si besoin
        if not image_path.exists():
            img_data = fetch_visual_from_brain(v["query"], v["api"])
            if img_data:
                with open(image_path, "wb") as f:
                    f.write(img_data)
                print(f"   ✅ Image sauvegardée")
            else:
                print("   ⚠️ Pas d'image, utilisation du fond par défaut")
        else:
            print("   ✅ Image déjà présente")
            
        # 2. Générer vidéo (forcer la régénération pour appliquer le nouveau style)
        print("   ⚙️ Assemblage vidéo (avec effet Zoom)...")
        success = create_enhanced_video(audio_path, image_path, video_path, title_clean)
        
        if success:
            size_mb = video_path.stat().st_size / (1024*1024)
            print(f"   ✅ Vidéo créée: {size_mb:.1f} MB")
            total_new += 1
            
    print(f"\n✅ {total_new} vidéos générées avec visuels !")

if __name__ == "__main__":
    main()
