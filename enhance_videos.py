# -*- coding: utf-8 -*-
"""
🎬 WIKIASK VIDEO ENHANCER
=========================
Récupère des images pertinentes pour chaque vidéo et régénère les MP4.
"""

import requests
import os
from pathlib import Path
import subprocess
import json
import time
from urllib.parse import quote

# Configuration
API_URL = "https://universal-api-hub.fly.dev"
AUDIO_DIR = Path("d:/moteur israelien/youtube_audio")
VIDEO_DIR = Path("d:/moteur israelien/youtube_videos")
IMAGE_DIR = Path("d:/moteur israelien/youtube_images")
IMAGE_DIR.mkdir(exist_ok=True)

# Liste des vidéos
VIDEOS = [
    {"id": 1, "title": "GTA 6 gaming", "query": "GTA 6 game city"},
    {"id": 2, "title": "AI Technology", "query": "artificial intelligence futuristic"},
    {"id": 3, "title": "Bitcoin Crypto", "query": "bitcoin cryptocurrency gold"},
    {"id": 4, "title": "Chatbot AI", "query": "robot technology ai"},
    {"id": 5, "title": "Future Jobs", "query": "office future technology"},
    {"id": 6, "title": "Weight Loss", "query": "healthy food fitness"},
    {"id": 7, "title": "TikTok App", "query": "smartphone social media"},
    {"id": 8, "title": "Video Games", "query": "gamer console controller"},
    {"id": 9, "title": "Netflix Series", "query": "watching tv movie popcorn"},
    {"id": 10, "title": "Ethereum Crypto", "query": "ethereum blockchain chart"},
    {"id": 11, "title": "Stock Market", "query": "stock market chart rising"},
    {"id": 12, "title": "Intermittent Fasting", "query": "clock hours health"},
    {"id": 13, "title": "Cheap Travel", "query": "airplane travel passport"},
    {"id": 14, "title": "Resume CV", "query": "job interview office"},
    {"id": 15, "title": "Learn English", "query": "books england flag"},
    {"id": 16, "title": "AI Agents", "query": "robot helping human"},
    {"id": 17, "title": "One Piece Anime", "query": "pirate ship ocean"},
    {"id": 18, "title": "PS5 Xbox", "query": "gamepad gaming setup"},
    {"id": 19, "title": "Dopamine", "query": "brain happiness happy"},
    {"id": 20, "title": "Hacker Scam", "query": "hacker computer security"},
]

def fetch_image(query, video_id):
    """Récupère une image via l'API Pexels du Cerveau."""
    print(f"   🔎 Recherche image: '{query}'...")
    try:
        # On utilise le mot clé "pexels" pour forcer l'usage de l'API image
        search_q = f"pexels photo {query}"
        resp = requests.get(f"{API_URL}/api/brain/query", params={"q": search_q, "lang": "en"}, timeout=10)
        
        if resp.status_code == 200:
            data = resp.json()
            if "results" in data and len(data["results"]) > 0:
                # Chercher une URL d'image dans les résultats
                image_url = None
                for res in data["results"]:
                    if "image" in res:
                        image_url = res["image"]
                        break
                    if "url" in res and (".jpg" in res["url"] or ".png" in res["url"] or "images.pexels.com" in res["url"]):
                        image_url = res["url"]
                        break
                
                if image_url:
                    # Télécharger
                    img_resp = requests.get(image_url, timeout=10)
                    if img_resp.status_code == 200:
                        img_path = IMAGE_DIR / f"image_{video_id:02d}.jpg"
                        with open(img_path, "wb") as f:
                            f.write(img_resp.content)
                        print(f"   ✅ Image téléchargée: {img_path.name}")
                        return img_path
        
        print("   ⚠️ Pas d'image trouvée, utilisation d'un backup...")
        return None
    except Exception as e:
        print(f"   ❌ Erreur fetch: {e}")
        return None

def create_video_with_image(audio_path, image_path, output_path, title):
    """Crée une vidéo avec image fixe + audio."""
    try:
        # Si pas d'image, on génère une couleur
        input_video = ""
        if image_path and image_path.exists():
            # Image en boucle
            input_video = f'-loop 1 -i "{image_path}"'
        else:
            # Couleur par défaut (bleu nuit)
            input_video = '-f lavfi -i color=c=0x0f172a:s=1920x1080:r=25'

        # Récupérer la durée audio
        probe = subprocess.run(f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{audio_path}"', shell=True, capture_output=True, text=True)
        try:
            duration = float(probe.stdout.strip())
        except:
            duration = 300 # Fallback 5min

        # Filtre complexe : Scale image + Overlay texte avec box semi-transparente
        # Utilisation de libx264 pour une compatibilité max
        
        # Filtres:
        # 1. Scale image en 1920x1080 (crop si nécessaire)
        # 2. Drawbox (fond semi-transparent pour le texte)
        # 3. Drawtext (Titre)
        
        filters = (
            f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
            f"drawbox=y=ih/2-80:color=black@0.6:width=iw:height=160:t=fill,"
            f"drawtext=text='{title}':fontcolor=white:fontsize=70:x=(w-text_w)/2:y=(h-text_h)/2:font=Arial"
        )
        
        if not image_path or not image_path.exists():
             filters = f"drawtext=text='{title}':fontcolor=white:fontsize=70:x=(w-text_w)/2:y=(h-text_h)/2:font=Arial"

        cmd = (
            f'ffmpeg -y {input_video} -i "{audio_path}" '
            f'-vf "{filters}" '
            f'-c:v libx264 -tune stillimage -c:a aac -b:a 192k -pix_fmt yuv420p '
            f'-shortest -t {duration} "{output_path}"'
        )
        
        subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return output_path.exists()
        
    except Exception as e:
        print(f"   ❌ Erreur ffmpeg: {e}")
        return False

def main():
    print("="*60)
    print("🎨 VIDÉO ENHANCER - AJOUT D'IMAGES")
    print("="*60)
    
    for v in VIDEOS:
        vid_id = v["id"]
        title_clean = v["title"]
        
        audio_path = AUDIO_DIR / f"audio_{vid_id:02d}_{getTitleCategory(vid_id)}.mp3"
        # Fallback pour trouver le fichier audio si le nommage diffère légèrement
        if not audio_path.exists():
            files = list(AUDIO_DIR.glob(f"audio_{vid_id:02d}_*.mp3"))
            if files: audio_path = files[0]
            else:
                print(f"⏩ Audio {vid_id} manquant, skip.")
                continue

        print(f"\n🎬 Vidéo {vid_id}: {title_clean}")
        
        # 1. Récupérer l'image
        img_path = IMAGE_DIR / f"image_{vid_id:02d}.jpg"
        if not img_path.exists():
            fetch_image(v["query"], vid_id)
        
        # 2. Régénérer la vidéo
        video_path = VIDEO_DIR / f"video_{vid_id:02d}.mp4"
        print(f"   ⚙️ Génération vidéo...")
        success = create_video_with_image(audio_path, img_path, video_path, title_clean)
        
        if success:
            size_mb = video_path.stat().st_size / (1024*1024)
            print(f"   ✅ Vidéo créée: {size_mb:.1f} MB")
        else:
            print(f"   ❌ Erreur création vidéo")

def getTitleCategory(id):
    # Mapping rapide ID -> Catégorie pour retrouver les fichiers (approximatif, le glob est plus sûr)
    cats = {1: "gaming", 2: "tech", 3: "finance", 4: "tech", 5: "tech", 6: "sante", 7: "tendance", 8: "gaming", 9: "entertainment", 10: "finance"}
    return cats.get(id, "tech")

if __name__ == "__main__":
    main()
