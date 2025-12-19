# 📚 Deep Search v10 - Documentation

## Vue d'ensemble

Deep Search v10 est un système de recherche académique transparente qui orchestre 21+ APIs pour produire des synthèses vérifiables avec citations inline et scoring explicite.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     DEEP SEARCH v10                         │
├─────────────────────────────────────────────────────────────┤
│  ORCHESTRATION                                              │
│  ├── 21+ APIs (PubMed, Scopus, IEEE, Springer, ArXiv...)   │
│  ├── Quotas par domaine (health, ai_ml, general)           │
│  └── Déduplication URL + similarité sémantique             │
├─────────────────────────────────────────────────────────────┤
│  SCORING TRANSPARENT                                        │
│  ├── Pertinence (25%) - Matching requête/snippets          │
│  ├── Autorité (25%) - % peer-reviewed/officiel             │
│  ├── Fraîcheur (25%) - % sources < 3 ans                   │
│  └── Diversité (25%) - Providers + types distincts         │
├─────────────────────────────────────────────────────────────┤
│  OUTPUT                                                     │
│  ├── Synthèse stricte (snippet-only)                        │
│  ├── Preuves par thème                                      │
│  ├── Tableau académique                                     │
│  ├── FAQ sourcée                                            │
│  └── Export Markdown                                        │
└─────────────────────────────────────────────────────────────┘
```

## APIs Disponibles

### Académique (10 APIs)
| API | Parser | Type |
|-----|--------|------|
| PubMed (NIH) | ✅ pubmed | peer_reviewed |
| Semantic Scholar | ✅ semantic_scholar | peer_reviewed |
| CrossRef | ✅ crossref | peer_reviewed |
| ArXiv | ✅ arxiv | preprint |
| Europe PMC | ✅ europe_pmc | peer_reviewed |
| DOAJ | ✅ doaj | peer_reviewed |
| CORE | ✅ core | peer_reviewed |
| Springer Nature | ✅ springer | peer_reviewed |
| IEEE Xplore | ✅ ieee | peer_reviewed |
| Scopus (Elsevier) | ✅ scopus | peer_reviewed |

### Officiel/Santé (5 APIs)
| API | Parser | Type |
|-----|--------|------|
| FDA Drug Labels | ✅ fda | official |
| ClinicalTrials.gov | ✅ clinicaltrials | official |
| WHO (OMS) | ✅ who | official |
| CDC (USA) | ✅ cdc | official |
| NIH | ✅ nih | official |

### Livres (2 APIs)
| API | Parser | Type |
|-----|--------|------|
| OpenLibrary | ✅ openlibrary | book |
| Google Books | ✅ google_books | book |

### Web/Encyclopédies (4 APIs)
| API | Parser | Type |
|-----|--------|------|
| Wikipedia FR | ✅ wikipedia | encyclopedia |
| Wikipedia EN | ✅ wikipedia | encyclopedia |
| Wikidata | ✅ wikidata | encyclopedia |
| SearXNG | ✅ searxng | web |

## Critères d'Acceptation

| Critère | Seuil | Conséquence si non atteint |
|---------|-------|----------------------------|
| Providers distincts | ≥ 12 | `requires_human_review = true` |
| Sources peer-review | ≥ 6 | `requires_human_review = true` |
| Sources officielles | ≥ 4 | `requires_human_review = true` |
| Score global | ≥ 70 | `requires_human_review = true` |
| Peer-review ratio | ≥ 30% | `requires_human_review = true` |
| Préprints majoritaires | < 50% | `requires_human_review = true` |

## Quotas par Domaine

### Santé (`health`)
- Academic: 5 sources minimum
- Official: 5 sources minimum
- Books: 2 maximum (masqués par défaut)

### IA/ML (`ai_ml`)
- Academic: 5 sources minimum
- Official: 2 sources minimum
- Books: 1 maximum

### Général (`general`)
- Academic: 4 sources minimum
- Official: 3 sources minimum
- Books: 2 maximum

## Badges

| Badge | Signification | Affichage |
|-------|---------------|-----------|
| ⚠️ Préprint | Source non peer-reviewed | Orange |
| 🏛️ Éditeur | Source d'éditeur majeur | Violet |
| 📄 Conférence | Acte de conférence | Bleu |
| 🌍 Traduit | Contenu traduit | Gris |

## Endpoints

### `GET /api/v6/deep-search`

**Paramètres:**
- `q` (required): Requête de recherche
- `lang` (optional): Langue (auto, fr, en, he, ar)

**Événements SSE:**
```
init → stage → orchestration_done → pipeline_debug → clusters → 
confidence → synthesis → evidence_by_theme → faq → references → complete
```

## Scoring

### Formule
```
score = 0.25 * pertinence + 0.25 * autorite + 0.25 * fraicheur + 0.25 * diversite
```

### Sous-scores
- **Pertinence**: % de sources alignées avec les termes de la requête
- **Autorité**: % de sources peer-reviewed ou officielles
- **Fraîcheur**: % de sources datant de moins de 3 ans
- **Diversité**: Normalisation du nombre de providers (objectif: 10) et types (objectif: 5)

## Anti-Hallucination

1. Chaque phrase factuelle DOIT être suivie de `[Source X]`
2. Un extrait direct entre guillemets DOIT accompagner la citation
3. Si l'information n'est pas dans les sources: "Information non vérifiable"
4. Les contradictions doivent être signalées explicitement

## Tests

```bash
cd backend
python -m pytest tests/test_deep_search_v9.py -v --tb=short
```

## Variables d'Environnement

```bash
# Clés API Éditeurs (optionnelles)
SPRINGER_API_KEY=
IEEE_API_KEY=
SCOPUS_API_KEY=
CORE_API_KEY=

# Monitoring
DEEP_SEARCH_LOG_LEVEL=INFO
ENABLE_REQUEST_TRACKING=true
```

## Changelog

### v10 (2024-12-15)
- ✅ 21+ APIs avec parsers
- ✅ Scoring transparent 4 sous-scores
- ✅ Détection de domaine automatique
- ✅ Quotas par catégorie
- ✅ Badges (Préprint, Éditeur, Conférence)
- ✅ Export Markdown
- ✅ Tests automatisés complets
