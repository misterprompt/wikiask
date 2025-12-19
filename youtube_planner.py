# -*- coding: utf-8 -*-
"""
🎬 GÉNÉRATEUR DE SCRIPTS YOUTUBE - HIGH TRAFFIC
================================================
Génère des scripts complets pour les 105 sujets vidéo
"""

import asyncio
import httpx
import json
from datetime import datetime

GROQ_API_KEY = "YOUR_GROQ_KEY"  # Sera pris de l'env
API_URL = "https://universal-api-hub.fly.dev"

# TOP 10 IDÉES À FORT TRAFIC (à prioriser)
HIGH_TRAFFIC_TOPICS = [
    {"id": 36, "title": "GTA 6 : TOUT ce qu'on sait", "potential": "1M+ vues", "reason": "Sujet hyper viral"},
    {"id": 1, "title": "ChatGPT vs Gemini vs Claude", "potential": "500K+ vues", "reason": "IA est tendance"},
    {"id": 21, "title": "Bitcoin à 100K$", "potential": "300K+ vues", "reason": "Crypto toujours populaire"},
    {"id": 2, "title": "10 Sites IA GRATUITS", "potential": "500K+ vues", "reason": "Format liste + gratuit"},
    {"id": 46, "title": "Perdre du poids : Ce qui marche", "potential": "1M+ vues", "reason": "Evergreen santé"},
    {"id": 96, "title": "TikTok banni aux USA ?", "potential": "500K+ vues", "reason": "Actualité chaude"},
    {"id": 37, "title": "Jeux les plus attendus 2025", "potential": "300K+ vues", "reason": "Gaming fort trafic"},
    {"id": 56, "title": "Meilleures séries Netflix 2025", "potential": "400K+ vues", "reason": "Entertainment populaire"},
    {"id": 66, "title": "Voyager pas cher", "potential": "300K+ vues", "reason": "Touche large audience"},
    {"id": 4, "title": "Métiers qui disparaissent avec l'IA", "potential": "500K+ vues", "reason": "Peur + curiosité"},
]

async def get_youtube_stats():
    """Récupère les stats YouTube du système."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{API_URL}/api/youtube/stats")
        if resp.status_code == 200:
            return resp.json()
        return None

async def generate_script_preview(topic_id: int):
    """Génère un aperçu de script."""
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.get(f"{API_URL}/api/youtube/topics/{topic_id}")
        if resp.status_code == 200:
            return resp.json()
        return None

def print_high_traffic_ideas():
    """Affiche les idées à fort trafic."""
    print("=" * 70)
    print("🔥 TOP 10 IDÉES YOUTUBE À FORT TRAFIC")
    print("=" * 70)
    print()
    
    for i, topic in enumerate(HIGH_TRAFFIC_TOPICS, 1):
        print(f"{i}. {topic['title']}")
        print(f"   📊 Potentiel: {topic['potential']}")
        print(f"   💡 Raison: {topic['reason']}")
        print()

def print_weekly_schedule():
    """Affiche le planning hebdomadaire."""
    print("=" * 70)
    print("📅 PLANNING SEMAINE 1")
    print("=" * 70)
    
    schedule = [
        ("Lundi", "GTA 6 : TOUT ce qu'on sait", "gaming"),
        ("Mardi", "10 Sites IA GRATUITS", "tech"),
        ("Mercredi", "Bitcoin à 100K$", "finance"),
        ("Jeudi", "Perdre du poids : Ce qui marche", "sante"),
        ("Vendredi", "TikTok banni aux USA ?", "tendance"),
    ]
    
    for day, title, cat in schedule:
        print(f"  {day:12} | {title:40} | #{cat}")
    print()

def print_category_stats():
    """Stats par catégorie."""
    print("=" * 70)
    print("📊 RÉPARTITION DES 105 SUJETS")
    print("=" * 70)
    
    categories = {
        "tech": 20,
        "finance": 15,
        "gaming": 10,
        "sante": 10,
        "entertainment": 10,
        "voyage": 10,
        "carriere": 10,
        "education": 10,
        "tendance": 10,
    }
    
    for cat, count in categories.items():
        bar = "█" * (count // 2)
        print(f"  {cat:15} | {bar} {count} vidéos")
    
    print(f"\n  TOTAL: 105 vidéos = 21 semaines de contenu")
    print()

def main():
    """Script principal."""
    print()
    print("🎬" * 35)
    print("   WIKIASK YOUTUBE AUTOMATION - 105 VIDÉOS")
    print("🎬" * 35)
    print()
    
    print_high_traffic_ideas()
    print_weekly_schedule()
    print_category_stats()
    
    print("=" * 70)
    print("🚀 PRÊT À GÉNÉRER")
    print("=" * 70)
    print()
    print("Pour générer un script, utilisez l'API:")
    print("  GET /api/youtube/generate/{topic_id}")
    print()
    print("Exemple avec topic 36 (GTA 6):")
    print("  curl https://universal-api-hub.fly.dev/api/youtube/generate/36")
    print()

if __name__ == "__main__":
    main()
