"""
🚀 MULTI-API ORCHESTRATOR
==========================
Orchestre les appels parallèles à toutes les APIs par catégorie.
Gère: timeouts, retry, circuit breaker, déduplication, scoring.
"""

import asyncio
import hashlib
import httpx
import logging
import time
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from urllib.parse import quote
from difflib import SequenceMatcher

from .api_registry import (
    API_REGISTRY, APIConfig, Category, SourceType,
    get_apis_by_category, get_all_enabled_apis, get_categories_summary
)
from .api_parsers import parse_api_response

logger = logging.getLogger(__name__)

# Import MEGA_APIS pour utiliser 60+ APIs
try:
    from .mega_api_registry import MEGA_APIS, MegaAPIFetcher
    from .mega_parsers import parse_mega_api_response
    MEGA_ENABLED = True
    logger.info(f"✅ MEGA_APIS loaded: {len(MEGA_APIS)} APIs disponibles")
except ImportError:
    MEGA_APIS = {}
    MEGA_ENABLED = False
    parse_mega_api_response = lambda name, data, query: []


# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

MAX_CONCURRENT_PER_CATEGORY = 5
GLOBAL_TIMEOUT = 30.0
SIMILARITY_THRESHOLD = 0.85  # Pour déduplication sémantique


# ══════════════════════════════════════════════════════════════════════════════
# MONITORING & LOGGING
# ══════════════════════════════════════════════════════════════════════════════

def log_search_metrics(request_id: str, query: str, metrics: Dict[str, Any]) -> None:
    """Log les métriques de recherche pour monitoring."""
    log_data = {
        "event": "deep_search_complete",
        "request_id": request_id,
        "query": query[:100],
        "providers_consulted": metrics.get("providers_count", 0),
        "sources_total": metrics.get("total_sources", 0),
        "sources_after_dedup": metrics.get("after_dedup", 0),
        "duplicates_removed": metrics.get("duplicates_removed", 0),
        "confidence_score": metrics.get("score", 0),
        "human_review": metrics.get("requires_human_review", False),
        "elapsed_ms": metrics.get("elapsed_ms", 0),
        "category_breakdown": metrics.get("by_category", {})
    }
    
    # Log structuré pour monitoring
    logger.info(
        f"📊 SEARCH_METRICS | req={request_id} | "
        f"providers={log_data['providers_consulted']} | "
        f"sources={log_data['sources_total']}→{log_data['sources_after_dedup']} | "
        f"score={log_data['confidence_score']} | "
        f"human_review={log_data['human_review']} | "
        f"elapsed_ms={log_data['elapsed_ms']}"
    )
    
    return log_data


def log_api_call(api_name: str, success: bool, results_count: int, elapsed_ms: float, error: str = None) -> None:
    """Log un appel API individuel."""
    if success:
        logger.debug(f"✓ API {api_name}: {results_count} results in {elapsed_ms:.0f}ms")
    else:
        logger.warning(f"✗ API {api_name}: FAILED ({error}) in {elapsed_ms:.0f}ms")


# ══════════════════════════════════════════════════════════════════════════════
# FONCTIONS UTILITAIRES
# ══════════════════════════════════════════════════════════════════════════════

def semantic_similarity(text1: str, text2: str) -> float:
    """Calcule la similarité entre deux textes."""
    if not text1 or not text2:
        return 0.0
    return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()


def compute_source_hash(source: Dict) -> str:
    """Génère un hash unique pour une source (pour déduplication)."""
    key = f"{source.get('title', '')}{source.get('url', '')}".lower()
    return hashlib.md5(key.encode()).hexdigest()[:12]


def is_duplicate(source: Dict, existing_sources: List[Dict]) -> bool:
    """Vérifie si une source est un doublon (URL ou similarité sémantique)."""
    source_url = source.get("url", "")
    source_title = source.get("title", "")
    
    for existing in existing_sources:
        # Check URL exacte
        if source_url and source_url == existing.get("url"):
            return True
        
        # Check similarité titre
        existing_title = existing.get("title", "")
        if semantic_similarity(source_title, existing_title) > SIMILARITY_THRESHOLD:
            return True
    
    return False


# ══════════════════════════════════════════════════════════════════════════════
# FETCHER INDIVIDUEL
# ══════════════════════════════════════════════════════════════════════════════

async def fetch_single_api(
    api_name: str,
    api_config: APIConfig,
    query: str,
    lang: str = "fr"
) -> Tuple[str, List[Dict], float]:
    """
    Fetch une seule API et parse les résultats.
    Returns: (api_name, parsed_results, elapsed_time)
    """
    start = time.time()
    results = []
    
    # Handler pour SearXNG (internal API)
    if api_config.url_template.startswith("internal://searxng"):
        try:
            from .smart_search_v7 import smart_search_v7
            searx_data = await smart_search_v7(query, num_results=15)
            
            # Parser les résultats SearXNG
            for link in searx_data.get("results", []):
                results.append({
                    "id": hashlib.md5(link.get("url", "").encode()).hexdigest()[:12],
                    "title": link.get("title", "")[:200],
                    "url": link.get("url", ""),
                    "snippet": link.get("snippet", link.get("content", ""))[:500],
                    "provider": f"SearXNG",
                    "provider_raw": link.get("parsed_url", [""])[1] if link.get("parsed_url") else "",
                    "source_type": "web",
                    "timestamp": datetime.now().strftime("%Y-%m-%d"),
                    "raw_confidence": 0.7,
                    "aggregator": "SearXNG"
                })
            
            logger.info(f"✓ SearXNG: {len(results)} results in {time.time()-start:.2f}s")
        except Exception as e:
            logger.error(f"✗ SearXNG error: {e}")
        
        return (api_name, results, time.time() - start)
    
    try:
        # Construire l'URL
        url = api_config.url_template.format(
            query=quote(query),
            lang=lang
        )
        
        logger.info(f"📡 CALLING {api_name}: {url[:80]}...")
        
        # Fetch avec timeout
        async with httpx.AsyncClient(timeout=api_config.timeout) as client:
            resp = await client.get(url, follow_redirects=True)
            
            if resp.status_code == 200:
                # Déterminer le type de contenu
                content_type = resp.headers.get("content-type", "")
                
                if "xml" in content_type or "atom" in content_type:
                    # XML/Atom (ArXiv)
                    data = resp.text
                else:
                    # JSON par défaut
                    data = resp.json()
                
                # Parser les résultats
                results = parse_api_response(api_config.parser, data, query)
                
                elapsed_ms = int((time.time() - start) * 1000)
                logger.info(f"✅ {api_name}: {len(results)} results in {elapsed_ms}ms")
                log_api_call(api_name, True, len(results), elapsed_ms)
            else:
                elapsed_ms = int((time.time() - start) * 1000)
                logger.warning(f"❌ {api_name}: HTTP {resp.status_code} in {elapsed_ms}ms")
                log_api_call(api_name, False, 0, elapsed_ms, f"HTTP {resp.status_code}")
                
    except asyncio.TimeoutError:
        elapsed_ms = int((time.time() - start) * 1000)
        logger.warning(f"⏰ {api_name}: TIMEOUT after {api_config.timeout}s")
        log_api_call(api_name, False, 0, elapsed_ms, "TIMEOUT")
    except httpx.ConnectError as e:
        elapsed_ms = int((time.time() - start) * 1000)
        logger.warning(f"🔌 {api_name}: Connection error - {str(e)[:50]}")
        log_api_call(api_name, False, 0, elapsed_ms, "CONNECTION_ERROR")
    except Exception as e:
        elapsed_ms = int((time.time() - start) * 1000)
        logger.error(f"💥 {api_name}: {type(e).__name__}: {str(e)[:100]}")
        log_api_call(api_name, False, 0, elapsed_ms, f"{type(e).__name__}")
    
    elapsed = time.time() - start
    return (api_name, results, elapsed)


# ══════════════════════════════════════════════════════════════════════════════
# FETCHER PAR CATÉGORIE
# ══════════════════════════════════════════════════════════════════════════════

async def fetch_category(
    category: Category,
    query: str,
    lang: str = "fr"
) -> Tuple[Category, List[Dict], Dict[str, float]]:
    """
    Fetch toutes les APIs d'une catégorie en parallèle.
    Returns: (category, all_results, api_timings)
    """
    apis = get_apis_by_category(category)
    
    if not apis:
        return (category, [], {})
    
    # Créer les tâches
    tasks = [
        fetch_single_api(api.parser, api, query, lang)
        for api in apis
    ]
    
    # Limiter la concurrence
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_PER_CATEGORY)
    
    async def limited_fetch(task):
        async with semaphore:
            return await task
    
    # Exécuter en parallèle
    results = await asyncio.gather(
        *[limited_fetch(t) for t in tasks],
        return_exceptions=True
    )
    
    # Agréger les résultats
    all_results = []
    timings = {}
    
    for result in results:
        if isinstance(result, Exception):
            logger.error(f"Category {category.value} task error: {result}")
            continue
        
        api_name, api_results, elapsed = result
        timings[api_name] = elapsed
        all_results.extend(api_results)
    
    return (category, all_results, timings)


# ══════════════════════════════════════════════════════════════════════════════
# MEGA APIS FETCHER (60+ APIs supplémentaires)
# ══════════════════════════════════════════════════════════════════════════════

async def fetch_mega_apis(query: str, max_apis: int = 30, domain: str = None) -> List[Dict]:
    """
    Fetch les APIs du MEGA_APIS registry en parallèle.
    FILTRE PAR DOMAINE pour ne pas appeler des APIs non pertinentes.
    Retourne des sources normalisées et PARSÉES.
    """
    if not MEGA_ENABLED or not MEGA_APIS:
        logger.debug("MEGA_APIS non disponible")
        return []
    
    all_results = []
    start = time.time()
    
    # Détecter le domaine si non fourni
    if not domain:
        q_lower = query.lower()
        
        # Détection par mots-clés
        if any(w in q_lower for w in ["médecine", "medical", "santé", "health", "maladie", "disease", 
                                       "symptôme", "symptom", "traitement", "treatment", "cancer",
                                       "diabète", "diabetes", "médicament", "drug", "diagnostic"]):
            domain = "health"
        elif any(w in q_lower for w in ["bitcoin", "crypto", "bourse", "stock", "finance", "économie", "economy"]):
            domain = "finance"
        elif any(w in q_lower for w in ["film", "movie", "série", "series", "musique", "music", "acteur", "actor"]):
            domain = "entertainment"
        elif any(w in q_lower for w in ["recette", "recipe", "cuisine", "food", "restaurant"]):
            domain = "food"
        elif any(w in q_lower for w in ["météo", "weather", "température", "temperature"]):
            domain = "weather"
        elif any(w in q_lower for w in ["code", "programming", "python", "javascript", "api", "github"]):
            domain = "tech"
        elif any(w in q_lower for w in ["voyage", "travel", "hôtel", "hotel", "vacances", "vacation"]):
            domain = "tourism"
        elif any(w in q_lower for w in ["foot", "football", "match", "sport", "équipe", "team"]):
            domain = "sports"
        else:
            domain = "knowledge"  # Domaine par défaut (Wikipedia, etc.)
    
    logger.info(f"🎯 MEGA_APIS domain detected: {domain}")
    
    # FILTRER les APIs par domaine
    relevant_apis = {
        name: config 
        for name, config in MEGA_APIS.items() 
        if domain in config.get("domains", [])
    }
    
    # Limiter le nombre d'APIs à appeler
    apis_to_call = list(relevant_apis.items())[:max_apis]
    logger.info(f"📡 MEGA_APIS: Calling {len(apis_to_call)} APIs for domain '{domain}'")
    
    async def fetch_one(api_name: str, config: Dict) -> List[Dict]:
        """Fetch une seule API avec timeout court et parse les résultats."""
        try:
            url = config["url"].format(query=quote(query))
            timeout = config.get("timeout", 2.0)
            
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.get(url, follow_redirects=True)
                
                if resp.status_code == 200:
                    # Essayer de parser comme JSON
                    try:
                        data = resp.json()
                    except:
                        data = resp.text
                    
                    # Utiliser les mega_parsers pour parser correctement
                    parsed = parse_mega_api_response(api_name, data, query)
                    
                    if parsed:
                        logger.debug(f"✓ MEGA {api_name}: {len(parsed)} results parsed")
                        return parsed
                    else:
                        # Si pas de parser spécifique, retourner un résultat générique
                        return [{
                            "id": f"mega_{api_name}_{hashlib.md5(url.encode()).hexdigest()[:8]}",
                            "title": f"Résultat de {api_name}",
                            "url": url,
                            "snippet": f"Données disponibles depuis {api_name}.",
                            "provider": api_name,
                            "source_type": "web",
                            "timestamp": datetime.now().strftime("%Y-%m-%d"),
                            "raw_confidence": 0.5,
                            "aggregator": "MEGA_APIS"
                        }]
        except Exception as e:
            logger.debug(f"MEGA {api_name}: {type(e).__name__}")
        return []
    
    # Appels parallèles
    tasks = [fetch_one(name, config) for name, config in apis_to_call]
    responses = await asyncio.gather(*tasks, return_exceptions=True)
    
    for resp in responses:
        if isinstance(resp, list):
            all_results.extend(resp)
        elif isinstance(resp, Exception):
            continue
    
    elapsed = int((time.time() - start) * 1000)
    logger.info(f"📦 MEGA_APIS: {len(all_results)} results from {len(apis_to_call)} APIs ({domain}) in {elapsed}ms")
    
    return all_results



# ══════════════════════════════════════════════════════════════════════════════
# ORCHESTRATEUR PRINCIPAL
# ══════════════════════════════════════════════════════════════════════════════

async def orchestrate_search(
    query: str,
    lang: str = "fr",
    categories: Optional[List[Category]] = None
) -> Dict[str, Any]:
    """
    Orchestre la recherche multi-API complète.
    
    Returns:
        {
            "sources": [...],
            "by_category": {...},
            "providers_consulted": [...],
            "timings": {...},
            "stats": {...}
        }
    """
    start = time.time()
    
    # Par défaut, toutes les catégories
    if categories is None:
        categories = list(Category)
    
    logger.info(f"🚀 Orchestrating search: '{query}' across {len(categories)} categories")
    
    # Fetch toutes les catégories en parallèle
    category_tasks = [
        fetch_category(cat, query, lang)
        for cat in categories
    ]
    
    # Exécuter avec timeout global
    try:
        category_results = await asyncio.wait_for(
            asyncio.gather(*category_tasks, return_exceptions=True),
            timeout=GLOBAL_TIMEOUT
        )
    except asyncio.TimeoutError:
        logger.error(f"Global orchestration timeout ({GLOBAL_TIMEOUT}s)")
        category_results = []
    
    # Agréger et dédupliquer
    all_sources: List[Dict] = []
    by_category: Dict[str, List[Dict]] = {}
    all_timings: Dict[str, float] = {}
    providers_consulted: List[str] = []
    
    for result in category_results:
        if isinstance(result, Exception):
            logger.error(f"Category error: {result}")
            continue
        
        category, sources, timings = result
        
        # Dédupliquer au fur et à mesure
        unique_sources = []
        for source in sources:
            if not is_duplicate(source, all_sources):
                all_sources.append(source)
                unique_sources.append(source)
                
                # Tracker les providers
                provider = source.get("provider")
                if provider and provider not in providers_consulted:
                    providers_consulted.append(provider)
        
        by_category[category.value] = unique_sources
        all_timings.update(timings)
    
    # ═══════════════════════════════════════════════════════════════════
    # MEGA APIS: Ajouter les 60+ APIs supplémentaires
    # ═══════════════════════════════════════════════════════════════════
    if MEGA_ENABLED:
        try:
            mega_results = await fetch_mega_apis(query, max_apis=40)
            for source in mega_results:
                if not is_duplicate(source, all_sources):
                    all_sources.append(source)
                    provider = source.get("provider")
                    if provider and provider not in providers_consulted:
                        providers_consulted.append(provider)
            
            if mega_results:
                by_category["mega_apis"] = mega_results
                logger.info(f"📦 Added {len(mega_results)} sources from MEGA_APIS")
        except Exception as e:
            logger.error(f"MEGA_APIS error: {e}")
    
    # Statistiques
    stats = {
        "total_sources": len(all_sources),
        "categories_searched": len(categories),
        "providers_count": len(providers_consulted),
        "total_time_ms": round((time.time() - start) * 1000),
        "by_source_type": {}
    }
    
    # Compter par type de source
    for source in all_sources:
        src_type = source.get("source_type", "unknown")
        stats["by_source_type"][src_type] = stats["by_source_type"].get(src_type, 0) + 1
    
    logger.info(f"📊 Orchestration complete: {stats['total_sources']} sources from {stats['providers_count']} providers in {stats['total_time_ms']}ms")
    
    return {
        "sources": all_sources,
        "by_category": by_category,
        "providers_consulted": providers_consulted,
        "timings": all_timings,
        "stats": stats,
        "query": query,
        "lang": lang
    }


# ══════════════════════════════════════════════════════════════════════════════
# SCORING TRANSPARENT
# ══════════════════════════════════════════════════════════════════════════════

def calculate_confidence_v7(sources: List[Dict], query: str) -> Dict[str, Any]:
    """
    Calcule le score de confiance avec sous-scores transparents.
    
    Formule:
    confidence_score = 0.25*pertinence + 0.25*peer_review + 0.25*freshness + 0.25*concordance
    
    SOUS-SCORES AFFICHÉS:
    - Pertinence: % de snippets contenant les termes de la requête
    - Autorité: % de sources peer-reviewed/officielles
    - Fraîcheur: % de sources < 3 ans
    - Diversité: nombre de providers / types distincts
    
    RÈGLES DE REVUE HUMAINE:
    - Score global < 50
    - Providers académiques < 3
    - peer_review_ratio < 30%
    - Total sources < 5
    """
    if not sources:
        return {
            "score": 0,
            "level": "faible",
            "sub_scores": {},
            "justification": "Aucune source trouvée.",
            "requires_human_review": True,
            "review_reasons": ["Aucune source disponible"],
            "providers_list": []
        }
    
    total = len(sources)
    current_year = datetime.now().year
    query_terms = query.lower().split()
    
    # 1. PERTINENCE (25%) - Matching avec la requête
    relevant_count = 0
    # Filtrer les termes: garder les courts SI la requête est courte
    filtered_terms = [t for t in query_terms if len(t) > 2] if len(query.strip()) > 5 else query_terms
    if not filtered_terms:
        filtered_terms = query_terms  # Fallback: utiliser tous les termes
    
    for source in sources:
        snippet = (source.get("snippet", "") + " " + source.get("title", "")).lower()
        matches = sum(1 for term in filtered_terms if term in snippet)
        # Pour les requêtes courtes, être plus permissif
        threshold = 0.3 if len(filtered_terms) > 2 else 0.5
        if matches >= len(filtered_terms) * threshold or (len(filtered_terms) == 1 and matches > 0):
            relevant_count += 1
    pertinence_score = relevant_count / total if total > 0 else 0
    
    # 2. AUTORITÉ / PEER REVIEW (25%)
    peer_reviewed_count = sum(
        1 for s in sources 
        if s.get("source_type") in ["peer_reviewed", "official"]
    )
    peer_review_ratio = peer_reviewed_count / total
    
    # 3. FRAÎCHEUR (25%)
    fresh_count = 0
    for source in sources:
        try:
            timestamp = source.get("timestamp", "")
            if timestamp:
                year = int(timestamp[:4])
                if year >= current_year - 3:
                    fresh_count += 1
        except:
            pass
    freshness_score = fresh_count / total
    
    # 4. DIVERSITÉ / CONCORDANCE (25%) - Nombre de providers et types
    unique_providers = set(s.get("provider", "") for s in sources if s.get("provider"))
    unique_types = set(s.get("source_type", "") for s in sources if s.get("source_type"))
    
    # Score basé sur la diversité (objectif: 10+ providers)
    provider_diversity = min(1.0, len(unique_providers) / 10)
    type_diversity = min(1.0, len(unique_types) / 5)
    concordance_score = (provider_diversity + type_diversity) / 2
    
    # SCORE FINAL (25% chaque sous-score)
    raw_score = (
        0.25 * pertinence_score +
        0.25 * peer_review_ratio +
        0.25 * freshness_score +
        0.25 * concordance_score
    )
    
    # Convertir en pourcentage (10-95)
    final_score = max(10, min(95, int(raw_score * 100)))
    
    # Niveau
    if final_score >= 70:
        level = "élevé"
    elif final_score >= 50:
        level = "moyen"
    else:
        level = "faible"
    
    # Justification textuelle détaillée
    justifications = []
    
    # Pertinence
    justifications.append(f"📌 Pertinence: {int(pertinence_score*100)}% ({relevant_count}/{total} sources alignées)")
    
    # Autorité
    if peer_review_ratio > 0.5:
        justifications.append(f"🎓 Autorité: {int(peer_review_ratio*100)}% peer-reviewed/officielles")
    else:
        justifications.append(f"⚠️ Autorité: seulement {int(peer_review_ratio*100)}% vérifiées")
    
    # Fraîcheur
    if freshness_score > 0.5:
        justifications.append(f"🕐 Fraîcheur: {int(freshness_score*100)}% sources récentes")
    else:
        justifications.append(f"📅 Fraîcheur: {int(freshness_score*100)}% sources récentes")
    
    # Diversité
    justifications.append(f"🌐 Diversité: {len(unique_providers)} providers, {len(unique_types)} types")
    
    # Flag review humaine - RÈGLES STRICTES
    review_reasons = []
    
    if final_score < 50:
        review_reasons.append(f"Score global faible ({final_score}/100)")
    
    if peer_review_ratio < 0.3:
        review_reasons.append(f"Seulement {int(peer_review_ratio*100)}% de sources peer-reviewed")
    
    if peer_reviewed_count < 3:
        review_reasons.append(f"Moins de 3 sources académiques ({peer_reviewed_count})")
    
    if len(unique_providers) < 3:
        review_reasons.append(f"Seulement {len(unique_providers)} provider(s) distinct(s)")
    
    if total < 5:
        review_reasons.append(f"Peu de sources ({total})")
    
    requires_human_review = len(review_reasons) > 0
    
    return {
        "score": final_score,
        "level": level,
        "sub_scores": {
            "pertinence": round(pertinence_score * 100),
            "autorite": round(peer_review_ratio * 100),
            "fraicheur": round(freshness_score * 100),
            "diversite": round(concordance_score * 100),
            "provider_diversity": len(unique_providers),
            "type_diversity": len(unique_types),
            "total_sources": total,
            "peer_reviewed_count": peer_reviewed_count,
            "fresh_count": fresh_count,
            "relevant_count": relevant_count
        },
        "justification": " | ".join(justifications),
        "justification_detailed": justifications,
        "requires_human_review": requires_human_review,
        "review_reasons": review_reasons,
        "providers_list": sorted(list(unique_providers))
    }


# ══════════════════════════════════════════════════════════════════════════════
# CLUSTERING THÉMATIQUE
# ══════════════════════════════════════════════════════════════════════════════

def cluster_by_theme(sources: List[Dict], query: str) -> Dict[str, List[Dict]]:
    """
    Organise les sources par thème détecté.
    """
    # Thèmes génériques
    themes = {
        "📊 Données Officielles": [],
        "🔬 Recherche Académique": [],
        "📚 Livres & Références": [],
        "🌐 Web & Actualités": [],
        "💊 Médical & Santé": [],
        "📈 Statistiques": [],
    }
    
    for source in sources:
        source_type = source.get("source_type", "")
        provider = source.get("provider", "").lower()
        
        # Classifier
        if source_type == "official":
            themes["📊 Données Officielles"].append(source)
        elif source_type == "peer_reviewed":
            themes["🔬 Recherche Académique"].append(source)
        elif source_type == "book":
            themes["📚 Livres & Références"].append(source)
        elif source_type == "data":
            themes["📈 Statistiques"].append(source)
        elif any(x in provider for x in ["fda", "nih", "clinical", "pubmed", "health"]):
            themes["💊 Médical & Santé"].append(source)
        else:
            themes["🌐 Web & Actualités"].append(source)
    
    # Retirer les thèmes vides
    return {k: v for k, v in themes.items() if v}


# ══════════════════════════════════════════════════════════════════════════════
# EXPORT
# ══════════════════════════════════════════════════════════════════════════════

__all__ = [
    "orchestrate_search",
    "calculate_confidence_v7",
    "cluster_by_theme",
    "fetch_single_api",
    "fetch_category"
]
