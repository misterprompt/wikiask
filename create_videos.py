# -*- coding: utf-8 -*-
"""
🎬 CRÉATION VIDÉOS + UPLOAD YOUTUBE
====================================
Assemble audio + visuel et prépare l'upload
"""

import subprocess
import os
from pathlib import Path
from datetime import datetime

# Dossiers
AUDIO_DIR = Path("d:/moteur israelien/youtube_audio")
VIDEO_DIR = Path("d:/moteur israelien/youtube_videos")
VIDEO_DIR.mkdir(exist_ok=True)

# Métadonnées des vidéos
VIDEO_METADATA = [
    {"id": 1, "title": "GTA 6 TOUT ce qu'on sait en 2025", "tags": ["GTA 6", "jeux video", "gaming", "2025"]},
    {"id": 2, "title": "10 Sites IA GRATUITS que vous devez connaître", "tags": ["IA", "gratuit", "sites", "ChatGPT"]},
    {"id": 3, "title": "Bitcoin à 100K$ - Réaliste ou Utopie", "tags": ["bitcoin", "crypto", "100K", "investissement"]},
    {"id": 4, "title": "ChatGPT vs Gemini vs Claude - Comparatif 2025", "tags": ["ChatGPT", "Gemini", "Claude", "IA"]},
    {"id": 5, "title": "Les métiers qui vont DISPARAITRE à cause de l'IA", "tags": ["IA", "métiers", "emploi", "futur"]},
    {"id": 6, "title": "Perdre du poids - Ce qui marche VRAIMENT", "tags": ["perte poids", "régime", "santé"]},
    {"id": 7, "title": "TikTok banni aux USA - Pourquoi et Quand", "tags": ["TikTok", "USA", "ban", "réseaux sociaux"]},
    {"id": 8, "title": "Les jeux les plus attendus de 2025", "tags": ["jeux", "2025", "gaming", "PS5", "Xbox"]},
    {"id": 9, "title": "Meilleures séries Netflix 2025", "tags": ["Netflix", "séries", "2025", "streaming"]},
    {"id": 10, "title": "Solana vs Ethereum - Qui va gagner", "tags": ["Solana", "Ethereum", "crypto", "blockchain"]},
    {"id": 11, "title": "Investir en Bourse - Guide pour Débutants", "tags": ["bourse", "investissement", "débutant", "finance"]},
    {"id": 12, "title": "Jeûne intermittent - Guide COMPLET", "tags": ["jeûne", "intermittent", "santé", "régime"]},
    {"id": 13, "title": "Voyager pas cher - Les astuces de pro", "tags": ["voyage", "pas cher", "astuces", "budget"]},
    {"id": 14, "title": "CV parfait - Le modèle qui marche", "tags": ["CV", "emploi", "carrière", "modèle"]},
    {"id": 15, "title": "Apprendre anglais GRATUITEMENT", "tags": ["anglais", "gratuit", "apprendre", "langue"]},
    {"id": 16, "title": "Agents IA autonomes - Le futur est là", "tags": ["IA", "agents", "autonome", "futur"]},
    {"id": 17, "title": "One Piece Netflix Saison 2 - Attentes", "tags": ["One Piece", "Netflix", "anime", "saison 2"]},
    {"id": 18, "title": "PS5 vs Xbox - Lequel choisir en 2025", "tags": ["PS5", "Xbox", "console", "gaming"]},
    {"id": 19, "title": "Dopamine detox - Vraiment efficace", "tags": ["dopamine", "detox", "santé mentale"]},
    {"id": 20, "title": "Les plus grandes arnaques de 2024", "tags": ["arnaques", "2024", "sécurité", "internet"]},
]

def create_simple_video(audio_path: Path, video_path: Path, title: str):
    """Crée une vidéo simple avec audio + fond noir avec texte."""
    
    # Créer une image de fond avec le titre
    # On utilise FFmpeg pour créer une vidéo avec fond coloré
    
    # Durée de l'audio
    probe_cmd = f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{audio_path}"'
    result = subprocess.run(probe_cmd, shell=True, capture_output=True, text=True)
    duration = float(result.stdout.strip()) if result.stdout.strip() else 300
    
    # Créer vidéo avec fond + audio
    # Fond gradient bleu-violet avec texte
    ffmpeg_cmd = f'''ffmpeg -y -f lavfi -i color=c=0x1a1a2e:s=1920x1080:d={duration} \
        -i "{audio_path}" \
        -vf "drawtext=text='{title[:50]}':fontsize=60:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2:font=Arial" \
        -c:v libx264 -preset fast -crf 23 \
        -c:a aac -b:a 128k \
        -shortest "{video_path}"'''
    
    subprocess.run(ffmpeg_cmd, shell=True, capture_output=True)
    return video_path.exists()

def main():
    print("=" * 70)
    print("🎬 CRÉATION DES VIDÉOS YOUTUBE")
    print("=" * 70)
    print()
    
    # Vérifier FFmpeg
    try:
        subprocess.run("ffmpeg -version", shell=True, capture_output=True, check=True)
        print("✅ FFmpeg détecté")
    except:
        print("❌ FFmpeg non trouvé!")
        print("   Installez: winget install FFmpeg")
        return
    
    # Créer les vidéos
    print("\n📹 Création des vidéos...")
    print("-" * 50)
    
    created = 0
    for meta in VIDEO_METADATA:
        audio_files = list(AUDIO_DIR.glob(f"audio_{meta['id']:02d}_*.mp3"))
        if not audio_files:
            print(f"   ⏭️ Audio {meta['id']} non trouvé")
            continue
        
        audio_path = audio_files[0]
        video_path = VIDEO_DIR / f"video_{meta['id']:02d}.mp4"
        
        if video_path.exists():
            print(f"   ✅ video_{meta['id']:02d}.mp4 existe déjà")
            created += 1
            continue
        
        print(f"   🎬 Création: {meta['title'][:40]}...")
        success = create_simple_video(audio_path, video_path, meta['title'])
        
        if success:
            size_mb = video_path.stat().st_size / (1024*1024)
            print(f"   ✅ video_{meta['id']:02d}.mp4 ({size_mb:.1f} MB)")
            created += 1
        else:
            print(f"   ❌ Échec création")
    
    print()
    print("=" * 70)
    print(f"✅ {created}/20 vidéos créées dans {VIDEO_DIR}")
    print("=" * 70)
    
    # Lister les vidéos
    print("\n📁 Vidéos prêtes:")
    for video in sorted(VIDEO_DIR.glob("*.mp4")):
        size = video.stat().st_size / (1024*1024)
        print(f"   📹 {video.name} ({size:.1f} MB)")

if __name__ == "__main__":
    main()
