"""
📚 API REGISTRY - Catalogue Exhaustif des Sources
==================================================
Organisation par catégorie pour orchestration intelligente.
Chaque API définit: url_template, parser, timeout, priority.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class SourceType(Enum):
    """Types de sources pour classification."""
    PEER_REVIEWED = "peer_reviewed"      # Articles scientifiques revus par pairs
    OFFICIAL = "official"                 # Sources gouvernementales/OMS
    BOOK = "book"                         # Livres et encyclopédies
    PREPRINT = "preprint"                 # Pré-publications non revues
    NEWS = "news"                         # Actualités
    WEB = "web"                           # Web général
    DATA = "data"                         # Données statistiques
    ENCYCLOPEDIA = "encyclopedia"         # Encyclopédies (Wikipedia)


class Category(Enum):
    """Catégories d'APIs."""
    ACADEMIC = "academic"
    OFFICIAL_HEALTH = "official_health"
    STATISTICS = "statistics"
    BOOKS = "books"
    WEB = "web"
    SPECIALIZED = "specialized"


@dataclass
class APIConfig:
    """Configuration d'une API."""
    name: str
    url_template: str
    category: Category
    source_type: SourceType
    timeout: float = 5.0
    priority: int = 1  # 1 = haute priorité
    requires_key: bool = False
    key_env_var: Optional[str] = None
    rate_limit: int = 10  # requêtes/minute
    parser: str = "default"  # Nom du parser à utiliser
    enabled: bool = True
    languages: List[str] = field(default_factory=lambda: ["en", "fr"])
    

# ══════════════════════════════════════════════════════════════════════════════
# REGISTRE COMPLET DES APIs
# ══════════════════════════════════════════════════════════════════════════════

API_REGISTRY: Dict[str, APIConfig] = {
    
    # ═══════════════════════════════════════════════════════════════════════
    # ACADÉMIQUE - Sources peer-reviewed
    # ═══════════════════════════════════════════════════════════════════════
    
    "pubmed": APIConfig(
        name="PubMed (NIH)",
        url_template="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term={query}&retmax=10&retmode=json",
        category=Category.ACADEMIC,
        source_type=SourceType.PEER_REVIEWED,
        timeout=8.0,
        priority=1,
        parser="pubmed"
    ),
    
    "semantic_scholar": APIConfig(
        name="Semantic Scholar",
        url_template="https://api.semanticscholar.org/graph/v1/paper/search?query={query}&limit=10&fields=title,abstract,year,authors,citationCount,url",
        category=Category.ACADEMIC,
        source_type=SourceType.PEER_REVIEWED,
        timeout=8.0,
        priority=1,
        parser="semantic_scholar"
    ),
    
    "crossref": APIConfig(
        name="CrossRef",
        url_template="https://api.crossref.org/works?query={query}&rows=10",
        category=Category.ACADEMIC,
        source_type=SourceType.PEER_REVIEWED,
        timeout=6.0,
        priority=1,
        parser="crossref"
    ),
    
    "arxiv": APIConfig(
        name="ArXiv",
        url_template="http://export.arxiv.org/api/query?search_query=all:{query}&start=0&max_results=5",
        category=Category.ACADEMIC,
        source_type=SourceType.PREPRINT,
        timeout=6.0,
        priority=2,
        parser="arxiv"
    ),
    
    "core": APIConfig(
        name="CORE",
        url_template="https://api.core.ac.uk/v3/search/works?q={query}&limit=10",
        category=Category.ACADEMIC,
        source_type=SourceType.PEER_REVIEWED,
        timeout=8.0,
        priority=2,
        requires_key=True,
        key_env_var="CORE_API_KEY",
        parser="core"
    ),
    
    "unpaywall": APIConfig(
        name="Unpaywall",
        url_template="https://api.unpaywall.org/v2/search?query={query}&email=contact@wikiask.io",
        category=Category.ACADEMIC,
        source_type=SourceType.PEER_REVIEWED,
        timeout=6.0,
        priority=2,
        parser="unpaywall"
    ),
    
    "europe_pmc": APIConfig(
        name="Europe PMC",
        url_template="https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={query}&format=json&resultType=lite&pageSize=10",
        category=Category.ACADEMIC,
        source_type=SourceType.PEER_REVIEWED,
        timeout=6.0,
        priority=2,
        parser="europe_pmc"
    ),
    
    "doaj": APIConfig(
        name="DOAJ (Open Access)",
        url_template="https://doaj.org/api/search/articles/{query}?pageSize=10",
        category=Category.ACADEMIC,
        source_type=SourceType.PEER_REVIEWED,
        timeout=6.0,
        priority=2,
        parser="doaj"
    ),
    
    "springer": APIConfig(
        name="Springer Nature",
        url_template="https://api.springernature.com/meta/v2/json?q={query}&p=10",
        category=Category.ACADEMIC,
        source_type=SourceType.PEER_REVIEWED,
        timeout=8.0,
        priority=1,
        requires_key=True,
        key_env_var="SPRINGER_API_KEY",
        parser="springer"
    ),
    
    "nature": APIConfig(
        name="Nature",
        url_template="https://www.nature.com/search?q={query}&order=relevance",
        category=Category.ACADEMIC,
        source_type=SourceType.PEER_REVIEWED,
        timeout=8.0,
        priority=1,
        parser="nature"
    ),
    
    "ieee": APIConfig(
        name="IEEE Xplore",
        url_template="https://ieeexploreapi.ieee.org/api/v1/search/articles?querytext={query}&max_records=10",
        category=Category.ACADEMIC,
        source_type=SourceType.PEER_REVIEWED,
        timeout=8.0,
        priority=1,
        requires_key=True,
        key_env_var="IEEE_API_KEY",
        parser="ieee"
    ),
    
    "scopus": APIConfig(
        name="Scopus (Elsevier)",
        url_template="https://api.elsevier.com/content/search/scopus?query={query}&count=10",
        category=Category.ACADEMIC,
        source_type=SourceType.PEER_REVIEWED,
        timeout=8.0,
        priority=1,
        requires_key=True,
        key_env_var="SCOPUS_API_KEY",
        parser="scopus"
    ),
    
    # ═══════════════════════════════════════════════════════════════════════
    # OFFICIEL & SANTÉ - Sources gouvernementales
    # ═══════════════════════════════════════════════════════════════════════
    
    "who": APIConfig(
        name="WHO (OMS)",
        url_template="https://www.who.int/api/iris/search?query={query}&limit=10",
        category=Category.OFFICIAL_HEALTH,
        source_type=SourceType.OFFICIAL,
        timeout=8.0,
        priority=1,
        parser="who"
    ),
    
    "cdc": APIConfig(
        name="CDC (USA)",
        url_template="https://tools.cdc.gov/api/v2/resources/media?topic={query}&max=10",
        category=Category.OFFICIAL_HEALTH,
        source_type=SourceType.OFFICIAL,
        timeout=6.0,
        priority=1,
        parser="cdc"
    ),
    
    "nih": APIConfig(
        name="NIH (National Institutes of Health)",
        url_template="https://api.nih.gov/nih/resources?query={query}&size=10",
        category=Category.OFFICIAL_HEALTH,
        source_type=SourceType.OFFICIAL,
        timeout=6.0,
        priority=1,
        parser="nih"
    ),
    
    "fda_drugs": APIConfig(
        name="FDA Drug Labels",
        url_template="https://api.fda.gov/drug/label.json?search={query}&limit=5",
        category=Category.OFFICIAL_HEALTH,
        source_type=SourceType.OFFICIAL,
        timeout=5.0,
        priority=1,
        parser="fda"
    ),
    
    "clinicaltrials": APIConfig(
        name="ClinicalTrials.gov",
        url_template="https://clinicaltrials.gov/api/v2/studies?query.term={query}&pageSize=10",
        category=Category.OFFICIAL_HEALTH,
        source_type=SourceType.OFFICIAL,
        timeout=8.0,
        priority=1,
        parser="clinicaltrials"
    ),
    
    "sante_publique_fr": APIConfig(
        name="Santé Publique France",
        url_template="https://www.santepubliquefrance.fr/recherche?search={query}",
        category=Category.OFFICIAL_HEALTH,
        source_type=SourceType.OFFICIAL,
        timeout=6.0,
        priority=1,
        languages=["fr"],
        parser="sante_publique_fr"
    ),
    
    # ═══════════════════════════════════════════════════════════════════════
    # STATISTIQUES & ÉCONOMIE
    # ═══════════════════════════════════════════════════════════════════════
    
    "world_bank": APIConfig(
        name="World Bank Data",
        url_template="https://api.worldbank.org/v2/country/all/indicator/{query}?format=json&per_page=10",
        category=Category.STATISTICS,
        source_type=SourceType.DATA,
        timeout=6.0,
        priority=2,
        parser="world_bank"
    ),
    
    "oecd": APIConfig(
        name="OECD Data",
        url_template="https://stats.oecd.org/sdmx-json/data/{query}",
        category=Category.STATISTICS,
        source_type=SourceType.DATA,
        timeout=8.0,
        priority=2,
        parser="oecd"
    ),
    
    "eurostat": APIConfig(
        name="Eurostat",
        url_template="https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/{query}",
        category=Category.STATISTICS,
        source_type=SourceType.DATA,
        timeout=8.0,
        priority=2,
        parser="eurostat"
    ),
    
    # ═══════════════════════════════════════════════════════════════════════
    # LIVRES & ÉDITIONS
    # ═══════════════════════════════════════════════════════════════════════
    
    "openlibrary": APIConfig(
        name="OpenLibrary",
        url_template="https://openlibrary.org/search.json?q={query}&limit=10",
        category=Category.BOOKS,
        source_type=SourceType.BOOK,
        timeout=5.0,
        priority=2,
        parser="openlibrary"
    ),
    
    "google_books": APIConfig(
        name="Google Books",
        url_template="https://www.googleapis.com/books/v1/volumes?q={query}&maxResults=10",
        category=Category.BOOKS,
        source_type=SourceType.BOOK,
        timeout=5.0,
        priority=2,
        parser="google_books"
    ),
    
    # ═══════════════════════════════════════════════════════════════════════
    # WEB GÉNÉRAL & ENCYCLOPÉDIES
    # ═══════════════════════════════════════════════════════════════════════
    
    "wikipedia_fr": APIConfig(
        name="Wikipedia FR",
        url_template="https://fr.wikipedia.org/api/rest_v1/page/summary/{query}",
        category=Category.WEB,
        source_type=SourceType.ENCYCLOPEDIA,
        timeout=4.0,
        priority=1,
        languages=["fr"],
        parser="wikipedia"
    ),
    
    "wikipedia_en": APIConfig(
        name="Wikipedia EN",
        url_template="https://en.wikipedia.org/api/rest_v1/page/summary/{query}",
        category=Category.WEB,
        source_type=SourceType.ENCYCLOPEDIA,
        timeout=4.0,
        priority=1,
        languages=["en"],
        parser="wikipedia"
    ),
    
    "wikidata": APIConfig(
        name="Wikidata",
        url_template="https://www.wikidata.org/w/api.php?action=wbsearchentities&search={query}&language={lang}&format=json&limit=5",
        category=Category.WEB,
        source_type=SourceType.ENCYCLOPEDIA,
        timeout=4.0,
        priority=2,
        parser="wikidata"
    ),
    
    "duckduckgo": APIConfig(
        name="DuckDuckGo",
        url_template="https://api.duckduckgo.com/?q={query}&format=json&no_html=1",
        category=Category.WEB,
        source_type=SourceType.WEB,
        timeout=4.0,
        priority=2,
        parser="duckduckgo"
    ),
    
    "searxng": APIConfig(
        name="SearXNG",
        url_template="internal://searxng",  # Géré par smart_search_v7
        category=Category.WEB,
        source_type=SourceType.WEB,
        timeout=12.0,
        priority=1,
        parser="searxng"
    ),
}


# ══════════════════════════════════════════════════════════════════════════════
# FONCTIONS D'ACCÈS AU REGISTRE
# ══════════════════════════════════════════════════════════════════════════════

def get_apis_by_category(category: Category) -> List[APIConfig]:
    """Retourne toutes les APIs d'une catégorie."""
    return [api for api in API_REGISTRY.values() if api.category == category and api.enabled]


def get_priority_apis(max_priority: int = 2) -> List[APIConfig]:
    """Retourne les APIs de haute priorité."""
    return [api for api in API_REGISTRY.values() if api.priority <= max_priority and api.enabled]


def get_apis_for_language(lang: str) -> List[APIConfig]:
    """Retourne les APIs supportant une langue donnée."""
    return [api for api in API_REGISTRY.values() if lang in api.languages and api.enabled]


def get_all_enabled_apis() -> Dict[str, APIConfig]:
    """Retourne toutes les APIs activées."""
    return {k: v for k, v in API_REGISTRY.items() if v.enabled}


def get_categories_summary() -> Dict[str, int]:
    """Résumé du nombre d'APIs par catégorie."""
    summary = {}
    for cat in Category:
        apis = get_apis_by_category(cat)
        summary[cat.value] = len(apis)
    return summary


# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION DES THÈMES DE CLUSTERING
# ══════════════════════════════════════════════════════════════════════════════

CLUSTER_THEMES = {
    "health": [
        "Épidémiologie",
        "Transmission",
        "Prévention",
        "Traitement",
        "Diagnostic",
        "Vaccins",
        "Symptômes",
        "Complications",
        "Facteurs de risque",
        "Politique de santé"
    ],
    "science": [
        "Méthodologie",
        "Résultats",
        "Discussion",
        "Contexte historique",
        "Applications pratiques",
        "Limitations",
        "Perspectives futures"
    ],
    "general": [
        "Définition",
        "Contexte",
        "Causes",
        "Conséquences",
        "Solutions",
        "Controverses",
        "Perspectives"
    ]
}


# ══════════════════════════════════════════════════════════════════════════════
# LOGGING INITIAL
# ══════════════════════════════════════════════════════════════════════════════

logger.info(f"📚 API Registry loaded: {len(API_REGISTRY)} APIs across {len(Category)} categories")
logger.info(f"   → {get_categories_summary()}")
