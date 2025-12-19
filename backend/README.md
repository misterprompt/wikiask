# 🧠 WikiAsk BRAIN - universal-api-hub

**Le Cerveau IA avec 50+ APIs Gratuites**

---

## 🎯 C'est quoi ?

**universal-api-hub** = Le CERVEAU central de WikiAsk
- Agrège **50+ APIs gratuites** en temps réel
- Détection automatique des APIs pertinentes selon la requête
- Fusion intelligente des données pour l'IA

---

## 🧠 MegaBrain (50+ APIs)

### Catégories

| Catégorie | APIs | Exemples |
|-----------|------|----------|
| **💰 Finance** | 5 | CoinGecko, Alpha Vantage, Finnhub, ExchangeRate |
| **📰 News** | 5 | NewsAPI, GNews, Currents, Spaceflight, HackerNews |
| **🔬 Science** | 6 | PubMed, arXiv, Semantic Scholar, OpenAlex, CrossRef, CORE |
| **📚 Knowledge** | 6 | Wikipedia, Wikidata, DBpedia, Open Library, REST Countries |
| **🌍 Geo/Weather** | 4 | OpenWeather, Open-Meteo, Nominatim, IP-API |
| **🎬 Entertainment** | 6 | TMDB, OMDB, TVMaze, RAWG, YouTube, iTunes |
| **🍽️ Food** | 4 | TheMealDB, Spoonacular, OpenFoodFacts, CocktailDB |
| **⚽ Sports** | 2 | TheSportsDB, NBA Stats |
| **💻 Tech** | 4 | GitHub, StackOverflow, NPM, PyPI |

### Comment ça marche

```
Requête utilisateur: "prix bitcoin aujourd'hui"
                    ↓
🧠 MegaBrain détecte: Finance + Crypto
                    ↓
Appelle en parallèle:
  ├── CoinGecko ✓
  ├── CoinMarketCap ✓
  ├── Alpha Vantage ✓
  ├── Finnhub ✓
  └── HackerNews ✓
                    ↓
Fusion des résultats + Envoi à l'IA
                    ↓
Réponse enrichie avec données temps réel
```

---

## 📡 Endpoints API

### Brain Direct
```bash
# Stats du cerveau (liste des 50+ APIs)
GET /api/brain/stats

# Interroger le cerveau directement
GET /api/brain/query?q=bitcoin&lang=fr
```

### Recherche
```bash
# Recherche rapide (liens)
GET /api/v6/search?q=query&lang=fr

# Deep Search (rapport IA)
GET /api/v6/deep-search?q=query&lang=fr

# Chat
POST /api/chat/stream
Body: { "message": "...", "lang": "fr" }
```

### Utilitaires
```bash
# Health check
GET /api/health

# Météo widget
GET /api/v6/weather?city=Paris&lang=fr
```

---

## 🏗️ Architecture

```
universal-api-hub/
├── main.py                      # FastAPI App
├── services/
│   ├── mega_api_brain.py        # 🧠 LE CERVEAU (50+ APIs)
│   ├── smart_search_v7.py       # Moteur de recherche
│   ├── smart_chat_agent.py      # Agent Chat
│   ├── ai_router.py             # Multi-provider IA
│   ├── content_filter.py        # Filtrage contenu adulte
│   ├── multi_api_orchestrator.py # Orchestration APIs
│   └── interfaces/              # Domaines spécialisés
│       ├── finance.py
│       ├── health.py
│       ├── entertainment.py
│       └── ...
├── endpoints/
│   ├── chat.py                  # /api/chat/*
│   ├── search.py                # /api/v6/search
│   ├── deep_search.py           # /api/v6/deep-search
│   └── trending.py              # /api/trending/*
```

---

## 🔧 Configuration

### Variables d'environnement requises

```env
# IA (au moins un)
GROQ_API_KEY=...
MISTRAL_API_KEY=...

# SearXNG
SEARXNG_URL=https://wikiask-searxng.fly.dev

# APIs (optionnelles pour enrichir)
OPENWEATHER_API_KEY=...
TMDB_API_KEY=...
NEWSAPI_ORG_KEY=...
COINMARKETCAP_KEY=...
ALPHA_VANTAGE_KEY=...
FINNHUB_KEY=...
```

---

## 🚀 Déploiement

```bash
# Fly.io
flyctl deploy --remote-only

# Local
uvicorn main:app --host 0.0.0.0 --port 8000
```

---

## 📊 Serveurs

| Service | URL | Specs |
|---------|-----|-------|
| **Backend (Cerveau)** | universal-api-hub.fly.dev | 1x shared 2GB RAM |
| **SearXNG** | wikiask-searxng.fly.dev | 2x machines |
| **Frontend** | wikiask.io | Netlify |

---

## 🔐 Sécurité

- **Filtrage contenu adulte** : Actif (SafeSearch + blacklist)
- **Rate limiting** : Oui
- **CORS** : Configuré pour wikiask.io

---

## 📈 Prochaines Features

- [ ] BRAIN (Mémoire utilisateur)
- [ ] VERSUS (Comparateur IA)
- [ ] PREDICT (Prédictions)
- [ ] Comptes utilisateurs
- [ ] Monétisation (Freemium)

---

**Version 9.0** | 50+ APIs | MegaBrain | Anti-Hallucination | Multi-Rapports
