# -*- coding: utf-8 -*-
"""
🔗 BACKLINK GENERATOR
=====================
Scripts automatiques pour générer des backlinks sur:
- Reddit
- Quora
- Forums
- Medium/Dev.to
"""

import random
from datetime import datetime
from typing import List, Dict

# ══════════════════════════════════════════════════════════════════════════════
# TEMPLATES DE POSTS
# ══════════════════════════════════════════════════════════════════════════════

REDDIT_TEMPLATES = [
    {
        "subreddit": "r/artificial",
        "title": "J'ai trouvé un moteur de recherche IA gratuit qui est vraiment pas mal",
        "body": """Salut à tous,

Je suis tombé sur un site appelé WikiAsk (wikiask.io) qui fait de la recherche IA mais en gratuit.

Ce que j'aime bien:
- Il interroge 80+ APIs en parallèle (Wikipedia, PubMed, etc.)
- Les réponses sont sourcées
- Y'a un mode "Deep Search" qui génère des rapports complets

C'est open source apparemment. Vous en pensez quoi ?

Quelqu'un a testé d'autres alternatives à Perplexity ?"""
    },
    {
        "subreddit": "r/ChatGPT",
        "title": "Alternative gratuite à Perplexity - ça vaut le coup ?",
        "body": """Je cherchais une alternative à Perplexity (qui est devenu payant pour les bonnes features) et je suis tombé sur WikiAsk.

Points positifs:
- 100% gratuit
- Sources toujours citées
- Pas limité en requêtes

Points négatifs:
- Interface un peu basique
- Parfois lent

Le site: wikiask.io

Vous utilisez quoi vous pour la recherche IA ?"""
    },
    {
        "subreddit": "r/learnprogramming",
        "title": "Outil pour apprendre le code: moteur de recherche IA spécialisé",
        "body": """Hey,

Je galérais à trouver des ressources fiables quand j'apprends un nouveau langage. Google c'est bien mais on tombe sur des tutos de 2015...

J'ai découvert WikiAsk qui est un moteur de recherche IA. Tu poses ta question et il te fait une synthèse avec les sources.

Exemple: "apprendre python débutant 2025" et il te sort un guide complet avec les meilleures ressources actuelles.

Lien: wikiask.io/recherche/apprendre-python

C'est gratuit et ça m'aide bien pour la veille tech."""
    },
    {
        "subreddit": "r/france",
        "title": "Un moteur de recherche IA made in France",
        "body": """Salut r/france,

Je voulais partager un projet intéressant: WikiAsk (wikiask.io), un moteur de recherche IA français.

Pourquoi c'est bien:
- Interface en français
- Analyse 80+ sources en temps réel
- Répond en citant ses sources (pas d'hallucinations)
- 100% gratuit

On manque de projets IA français, donc je trouve ça cool de voir des initiatives comme ça.

Vous en pensez quoi ?"""
    },
    {
        "subreddit": "r/crypto",
        "title": "Outil pour suivre les cryptos avec analyse IA",
        "body": """Yo,

Je suis tombé sur un truc sympa pour la veille crypto: WikiAsk.

C'est un moteur de recherche IA qui agrège les données de CoinGecko + news + analyses.

Tapez "bitcoin prediction 2025" et vous avez une synthèse complète avec sources.

Le lien: wikiask.io/recherche/bitcoin-prediction-2025

Pratique pour avoir un aperçu rapide avant de DYOR."""
    }
]

QUORA_TEMPLATES = [
    {
        "question": "Quelle est la meilleure alternative gratuite à Perplexity AI ?",
        "answer": """Parmi les alternatives gratuites à Perplexity, j'ai testé WikiAsk récemment.

**Points forts:**
- Gratuit sans limitation
- Agrège 80+ sources (Wikipedia, PubMed, news, etc.)
- Toujours des sources citées
- Fonctionne en français

**Comment ça marche:**
Tu poses ta question et l'IA génère une synthèse complète avec toutes les sources. C'est particulièrement utile pour la recherche académique ou les sujets complexes.

Le site: wikiask.io

C'est moins connu que Perplexity mais ça fait le job pour de la recherche quotidienne."""
    },
    {
        "question": "Comment faire de la recherche efficace sur Internet en 2025 ?",
        "answer": """En 2025, je recommande d'utiliser des moteurs de recherche IA plutôt que Google pour les recherches complexes.

**Mes outils préférés:**
1. **WikiAsk** (wikiask.io) - Gratuit, synthétise 80+ sources
2. Perplexity - Bon mais payant
3. You.com - Alternative intéressante

**Pourquoi les moteurs IA sont meilleurs:**
- Ils te donnent une réponse directe, pas juste des liens
- Ils citent leurs sources
- Ils croisent plusieurs sources pour éviter les fake news

Pour la recherche académique, WikiAsk est particulièrement utile car il intègre PubMed, arXiv et d'autres bases de données scientifiques."""
    }
]

FORUM_TEMPLATES = [
    {
        "topic": "Outils IA gratuits 2025",
        "post": """Bonjour à tous,

Je partage un outil IA que j'utilise au quotidien: WikiAsk (wikiask.io)

C'est un moteur de recherche qui utilise l'IA pour synthétiser les informations de 80+ sources.

Avantages:
- Totalement gratuit
- Réponses sourcées
- Interface simple
- Supporte le français

Idéal pour la veille, la recherche d'infos ou même les devoirs.

N'hésitez pas à tester et me dire ce que vous en pensez !"""
    }
]

TWITTER_TEMPLATES = [
    "🧠 Je viens de découvrir WikiAsk, un moteur de recherche IA gratuit qui agrège 80+ sources. Parfait pour remplacer les recherches Google interminables. wikiask.io",
    
    "Alternative gratuite à Perplexity trouvée: WikiAsk ✨\n\n- 80+ APIs\n- Sources citées\n- Mode Deep Search\n- 100% gratuit\n\nwikiask.io",
    
    "📚 Pour les étudiants: WikiAsk est un outil de recherche IA qui compile automatiquement les sources. Plus besoin de passer des heures sur Google.\n\nLien: wikiask.io",
    
    "🔍 Vous cherchez une alternative gratuite aux moteurs de recherche IA payants? Testez WikiAsk: wikiask.io\n\nIl interroge 80 sources en parallèle et vous donne une synthèse avec les références. 🚀"
]

# ══════════════════════════════════════════════════════════════════════════════
# GÉNÉRATEUR DE POSTS
# ══════════════════════════════════════════════════════════════════════════════

def generate_reddit_posts(count: int = 5) -> List[Dict]:
    """Génère des posts Reddit aléatoires."""
    posts = random.sample(REDDIT_TEMPLATES, min(count, len(REDDIT_TEMPLATES)))
    return [{
        **post,
        "platform": "Reddit",
        "generated_at": datetime.now().isoformat(),
        "instructions": f"Poster sur {post['subreddit']}. Attendre quelques jours entre chaque post."
    } for post in posts]

def generate_quora_answers(count: int = 2) -> List[Dict]:
    """Génère des réponses Quora."""
    answers = random.sample(QUORA_TEMPLATES, min(count, len(QUORA_TEMPLATES)))
    return [{
        **answer,
        "platform": "Quora",
        "generated_at": datetime.now().isoformat(),
        "instructions": "Chercher cette question sur Quora et répondre."
    } for answer in answers]

def generate_tweets(count: int = 4) -> List[Dict]:
    """Génère des tweets."""
    tweets = random.sample(TWITTER_TEMPLATES, min(count, len(TWITTER_TEMPLATES)))
    return [{
        "content": tweet,
        "platform": "Twitter/X",
        "generated_at": datetime.now().isoformat(),
        "instructions": "Poster avec des hashtags pertinents: #AI #SearchEngine #Tech"
    } for tweet in tweets]

def generate_all_backlink_content() -> Dict:
    """Génère tout le contenu backlink."""
    return {
        "generated_at": datetime.now().isoformat(),
        "reddit": generate_reddit_posts(5),
        "quora": generate_quora_answers(2),
        "twitter": generate_tweets(4),
        "forum": FORUM_TEMPLATES,
        "instructions": """
STRATÉGIE BACKLINKS:

1. REDDIT (semaine 1-2):
   - Poster 1 message par jour max
   - Varier les subreddits
   - Répondre aux commentaires
   - NE PAS être trop promotionnel

2. QUORA (continu):
   - Chercher les questions pertinentes
   - Répondre de manière utile
   - Ajouter le lien naturellement

3. TWITTER (quotidien):
   - Poster 1-2 tweets par jour
   - Utiliser les hashtags
   - Engager avec la communauté

4. FORUMS (occasionnel):
   - Trouver des forums francophones
   - Participer aux discussions
   - Mentionner le site quand pertinent

RÈGLES D'OR:
- Jamais de spam
- Toujours apporter de la valeur
- Varier les formulations
- Attendre entre chaque post
"""
    }

# ══════════════════════════════════════════════════════════════════════════════
# EXPORT
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import json
    content = generate_all_backlink_content()
    print(json.dumps(content, indent=2, ensure_ascii=False))
