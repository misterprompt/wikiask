# 🚀 WikiAsk - Moteur de Recherche IA Nouvelle Génération

> **Valeur Enterprise : 120 000€** | Production : [wikiask.io](https://wikiask.io)

WikiAsk est une plateforme de recherche intelligente qui combine **IA adaptive**, **données temps réel**, et **analyse approfondie** pour offrir une expérience de recherche sans précédent.

---

## 📋 Table des Matières

- [Fonctionnalités Actuelles](#-fonctionnalités-actuelles)
- [Roadmap IA Avancée](#-roadmap-ia-avancée)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Déploiement](#-déploiement)
- [APIs Intégrées](#-apis-intégrées)
- [Tarification Enterprise](#-tarification-enterprise)

---

## ✨ Fonctionnalités Actuelles

### 🔍 **Recherche Intelligente (Speed Mode)**
| Feature | Description |
|---------|-------------|
| ⚡ Classification IA | Détection du domaine en 200-300ms |
| 🔗 15+ Liens Web | Résultats pertinents via SearXNG |
| 🖼️ Images | Galerie d'images liées à la recherche |
| 📍 Recherche Locale | Résultats géolocalisés (restaurants, commerces) |
| 📊 Résumé IA | Synthèse automatique des résultats |

### 💬 **Assistant IA (Chat Mode)**
| Feature | Description |
|---------|-------------|
| 🧠 IA Adaptive | Routage vers le meilleur modèle (Groq, Gemini, Mistral) |
| 💾 Mémoire Illimitée | Historique de conversation persistant |
| 🌊 Streaming SSE | Réponses en temps réel |
| 🌍 Multilingue | Détection auto + réponse dans la langue de l'utilisateur |
| 🔗 Sources Citées | Liens vers les données utilisées |
| 🖼️ Images Contextuelles | Photo liée à chaque réponse |

### 📚 **Recherche Approfondie (Expert Mode)**
| Feature | Description |
|---------|-------------|
| 🔬 Multi-Sources | 12+ providers académiques en parallèle |
| 📊 Score de Confiance | Analyse transparente avec sous-scores |
| 🗂️ Clustering Thématique | Organisation automatique par thème |
| 📝 Synthèse Académique | Rapport structuré avec citations |
| ❓ FAQ Automatique | 3 questions/réponses générées |
| 📥 Export Markdown | Téléchargement du rapport complet |

### 📰 **Actualités & Trending**
| Feature | Description |
|---------|-------------|
| 🌐 Actualités Générales | GNews + NewsAPI |
| 🎬 Culture & Lifestyle | Cinéma, cuisine, voyages, bien-être |
| 🖼️ Belles Images | Unsplash HD pendant le chargement |

---

## 🧠 Roadmap IA Avancée

### Phase 1 : Multi-Langues (Semaine 1)
```
📅 Durée : 2-3 jours
💰 Valeur : 5 000€
📊 Status : 🟡 Planifié
```

**Fonctionnalités :**
- 🌍 Traduction temps réel 50+ langues
- 🔍 Recherche multilingue (query FR → sources EN, DE, ES, ZH...)
- 📝 Réponse dans la langue de l'utilisateur
- 🎯 Langues prioritaires : FR, EN, ES, DE, IT, PT, ZH, JA, KO, RU, AR, HE

**Architecture :**
```
User Query (FR) → Translation API → Multi-lang Search → 
Aggregate Results → Translate Back → Response (FR)
```

---

### Phase 2 : Voice Search (Semaine 1-2)
```
📅 Durée : 3-4 jours
💰 Valeur : 8 000€
📊 Status : 🟡 Planifié
```

**Fonctionnalités :**
- 🎤 Speech-to-Text (Whisper)
- 🔊 Text-to-Speech (ElevenLabs / Edge TTS)
- 🗣️ Conversation vocale complète
- 📱 Optimisé mobile

**Cas d'usage :**
- Recherche mains libres (voiture, cuisine)
- Accessibilité (malvoyants)
- Rapidité sur mobile

---

### Phase 3 : RAG Documents Privés (Semaine 2-3)
```
📅 Durée : 5-7 jours
💰 Valeur : 12 000€
📊 Status : 🟡 Planifié
```

**Fonctionnalités :**
- 📁 Upload PDF, Word, Excel, PowerPoint
- 🔢 Indexation vectorielle (embeddings)
- 🔍 Recherche sémantique dans les documents
- 🔗 Hybride : Web + Documents internes
- 📊 Citations avec numéro de page

**Architecture :**
```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│ Upload Doc  │ → │ Chunking +   │ → │ Vector DB   │
│ PDF/Word    │    │ Embeddings   │    │ (Qdrant)    │
└─────────────┘    └──────────────┘    └─────────────┘
                          ↑
┌─────────────┐    ┌──────┴───────┐    ┌─────────────┐
│ User Query  │ → │ Semantic     │ → │ LLM Context │
│             │    │ Search       │    │ = Réponse   │
└─────────────┘    └──────────────┘    └─────────────┘
```

**Cas d'usage :**
- "Trouve les clauses de résiliation dans nos contrats"
- "Résume le rapport Q3 2024"
- "Compare les specs produit A vs B"

---

### Phase 4 : Agents Automatisés (Semaine 3-4)
```
📅 Durée : 7-10 jours
💰 Valeur : 15 000€
📊 Status : 🟡 Planifié
```

**Types d'agents :**
| Agent | Description |
|-------|-------------|
| 📰 Veille Concurrence | Monitoring automatique des concurrents |
| 📊 Rapport Marché | Synthèses périodiques d'un secteur |
| 🔔 Alertes Recherche | Notification si nouveau contenu détecté |
| 📈 KPI Dashboard | Tableau de bord personnalisé |

**Livraison :**
- 📧 Email digest (quotidien/hebdo/mensuel)
- 💬 Slack/Teams notification
- 📊 Dashboard web

---

### Phase 5 : Fine-tuning Personnalisé (Semaine 4+)
```
📅 Durée : 10-15 jours
💰 Valeur : 15 000€
📊 Status : 🟡 Planifié
```

**Processus :**
1. Collecte données client (Q&A, documentation)
2. Préparation dataset (format JSONL)
3. Fine-tuning modèle (Mistral/Llama)
4. Évaluation et itérations
5. Déploiement modèle custom

**Avantages :**
- 🎯 Expertise métier intégrée
- 🔒 Modèle propriétaire
- 📉 Moins d'hallucinations sur le domaine

---

## 🏗️ Architecture

### Backend (Python + FastAPI)
```
backend/
├── main.py                 # Point d'entrée FastAPI
├── endpoints/
│   ├── chat.py            # SSE Chat streaming
│   ├── search.py          # Recherche rapide
│   ├── deep_search.py     # Recherche approfondie
│   └── trending.py        # Articles trending
├── services/
│   ├── ai_router.py       # Routage IA multi-provider
│   ├── smart_search_v7.py # Classification + recherche
│   ├── smart_chat_agent.py# Agent conversationnel
│   └── multi_api_orchestrator.py # Agrégation sources
└── Dockerfile             # Déploiement Fly.io
```

### Frontend (Next.js + React)
```
frontend/
├── app/
│   ├── page.tsx           # Page principale
│   ├── about/             # Page À propos
│   └── legal/             # Mentions légales
├── components/
│   ├── ChatInterface.tsx      # Interface chat
│   ├── SearchInterface.tsx    # Interface recherche
│   └── DeepSearchInterface.tsx# Interface expert
└── netlify.toml           # Déploiement Netlify
```

### Infrastructure
```
┌─────────────────┐     ┌─────────────────┐
│    Netlify      │     │    Fly.io       │
│   (Frontend)    │────▶│   (Backend)     │
│   wikiask.io    │     │ universal-api-hub│
└─────────────────┘     └─────────────────┘
                               │
         ┌─────────────────────┼─────────────────────┐
         ▼                     ▼                     ▼
   ┌──────────┐         ┌──────────┐         ┌──────────┐
   │  Groq    │         │ Gemini   │         │ Mistral  │
   │  (IA)    │         │  (IA)    │         │  (IA)    │
   └──────────┘         └──────────┘         └──────────┘
```

---

## 🔧 Installation

### Prérequis
- Python 3.11+
- Node.js 18+
- npm ou pnpm

### Backend
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env  # Configurer les API keys
uvicorn main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Variables d'environnement
```env
# Backend (.env)
GROQ_API_KEY=gsk_...
GOOGLE_API_KEY=AI...
MISTRAL_API_KEY=...
OPENROUTER_API_KEY=sk-or-...
SEARXNG_URL=http://searxng:8080
NEWS_API_KEY=...
GNEWS_API_KEY=...
```

---

## 🚀 Déploiement

### Backend → Fly.io
```bash
cd backend
flyctl deploy --remote-only
```

### Frontend → Netlify
```bash
cd frontend
npm run build
netlify deploy --prod --dir=out
```

---

## 📊 APIs Intégrées

### IA & LLM
| Provider | Modèles | Usage |
|----------|---------|-------|
| Groq | Llama 3.3, Mixtral | Réponses rapides |
| Google Gemini | Gemini 2.0 Flash | Créativité |
| Mistral | Mistral Large | Factuel |
| OpenRouter | DeepSeek, Claude | Backup |

### Recherche Web
| API | Fonction |
|-----|----------|
| SearXNG | Méta-moteur (Google, Bing, DuckDuckGo) |
| Unsplash | Images HD |

### Données Temps Réel
| Domaine | API |
|---------|-----|
| 🌤️ Météo | OpenWeather, Wttr.in |
| 💰 Crypto | CoinGecko |
| 🎬 Cinéma | TMDB |
| 📰 News | GNews, NewsAPI |
| 📍 Local | OpenStreetMap, Nominatim |

### Académique
| API | Type |
|-----|------|
| PubMed | Médical |
| CrossRef | DOI/Citations |
| OpenAlex | Open Access |
| CORE | Articles |

---

## 💰 Tarification Enterprise

### Package Standard (25K€)
- ✅ Produit actuel complet
- ✅ Support email
- ✅ Mises à jour 1 an

### Package Premium (65K€)
- ✅ Tout Standard +
- ✅ Multi-langues (50+)
- ✅ Voice Search
- ✅ Support prioritaire
- ✅ Formation (8h)

### Package Enterprise (120K€)
- ✅ Tout Premium +
- ✅ RAG Documents privés
- ✅ Agents automatisés
- ✅ Fine-tuning personnalisé
- ✅ SSO / SAML
- ✅ White-label
- ✅ Support 24/7
- ✅ SLA 99.9%

---

## 🌐 URLs

| Environnement | URL |
|---------------|-----|
| 🌍 Production | https://wikiask.io |
| 🔧 Backend API | https://universal-api-hub.fly.dev |
| 📚 API Docs | https://universal-api-hub.fly.dev/docs |

---

## 📝 License

MIT License - Voir [LICENSE](LICENSE)

---

## 🤝 Contact

**WikiAsk Team**
- 🌐 Website : [wikiask.io](https://wikiask.io)
- 📧 Contact : contact@wikiask.io

---

**Made with ❤️ and 🧠 AI**
