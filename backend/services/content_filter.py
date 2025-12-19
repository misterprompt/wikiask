# -*- coding: utf-8 -*-
"""
🛡️ CONTENT FILTER - Filtrage de contenu inapproprié
====================================================
Blacklist de domaines et mots-clés pour éliminer:
- Contenu adulte/pornographique
- Arnaques et sites douteux
- Spam et contenu malveillant
"""

import re
from typing import List, Dict, Any

# ═══════════════════════════════════════════════════════════════════
# BLACKLISTS
# ═══════════════════════════════════════════════════════════════════

# Domaines à bloquer (patterns regex)
BLOCKED_DOMAINS = [
    # Adult content
    r"pornhub\.com", r"xvideos\.com", r"xnxx\.com", r"xhamster\.com",
    r"redtube\.com", r"youporn\.com", r"tube8\.com", r"spankbang\.com",
    r"chaturbate\.com", r"onlyfans\.com", r"brazzers\.com", r"bangbros\.com",
    r"livejasmin\.com", r"stripchat\.com", r"cam4\.com", r"bongacams\.com",
    r"pornbb\.org", r"porn\.com", r"sex\.com", r"xxx\.com",
    r"adultfriendfinder\.com", r"ashleymadison\.com",
    r".*\.xxx$", r".*\.adult$", r".*\.porn$", r".*\.sex$",
    
    # Arnaques connues
    r".*casino.*bonus.*", r".*slots.*free.*", r".*betting.*",
    r".*crypto.*profit.*", r".*bitcoin.*doubler.*",
    r".*forex.*signal.*", r".*binary.*options.*",
    r".*get.*rich.*quick.*", r".*easy.*money.*",
    
    # Sites douteux / spam
    r".*\.ru/.*adult.*", r".*\.cn/.*download.*",
    r".*torrent.*", r".*piratebay.*", r".*1337x.*",
    r".*crack.*download.*", r".*keygen.*",
    
    # Dating spam
    r".*meet.*singles.*", r".*hot.*girls.*", r".*sexy.*women.*",
    r".*dating.*site.*free.*",
]

# Mots-clés à bloquer dans le titre/snippet
BLOCKED_KEYWORDS = [
    # Contenu sexuel explicite
    "porn", "porno", "xxx", "sex video", "nude", "naked", "nsfw",
    "escort", "prostitution", "webcam girl", "camgirl", "onlyfans leak",
    "hentai", "milf", "anal", "blowjob", "creampie", "gangbang",
    "sexe gratuit", "film x", "video porno", "site adulte",
    
    # Arnaques
    "casino bonus", "free slots", "bet now", "win money fast",
    "crypto doubler", "bitcoin profit", "forex signals", "binary options",
    "get rich quick", "earn $1000/day", "make money online fast",
    "miracle cure", "weight loss pill", "enlarge your",
    "nigerian prince", "lottery winner", "claim your prize",
    "arnaque", "escroquerie", "pyramide ponzi",
    
    # Spam / Malware
    "download crack", "free keygen", "torrent download",
    "hack tool", "password generator", "free robux", "free vbucks",
    "click here now", "limited time offer", "act now",
    
    # Dating spam
    "hot singles", "lonely women", "meet girls tonight",
    "femmes chaudes", "rencontres sexy", "plan cul",
]

# Patterns regex pour détection
BLOCKED_PATTERNS = [
    re.compile(r'\b(porn|xxx|sex|nude|naked|escort)\b', re.IGNORECASE),
    re.compile(r'\b(casino|betting|slots|gambling)\b', re.IGNORECASE),
    re.compile(r'\b(crack|keygen|torrent|warez)\b', re.IGNORECASE),
    re.compile(r'\b(viagra|cialis|pharmacy)\b', re.IGNORECASE),
    re.compile(r'(18\+|adulte|x{3,})', re.IGNORECASE),
    re.compile(r'(free.*download.*crack|hack.*tool)', re.IGNORECASE),
]


# ═══════════════════════════════════════════════════════════════════
# FILTER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════

def is_domain_blocked(url: str) -> bool:
    """Vérifie si le domaine est dans la blacklist."""
    if not url:
        return False
    
    url_lower = url.lower()
    for pattern in BLOCKED_DOMAINS:
        if re.search(pattern, url_lower):
            return True
    return False


def contains_blocked_content(text: str) -> bool:
    """Vérifie si le texte contient du contenu bloqué."""
    if not text:
        return False
    
    text_lower = text.lower()
    
    # Check keywords
    for keyword in BLOCKED_KEYWORDS:
        if keyword.lower() in text_lower:
            return True
    
    # Check patterns
    for pattern in BLOCKED_PATTERNS:
        if pattern.search(text):
            return True
    
    return False


def filter_search_results(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Filtre une liste de résultats de recherche.
    Supprime les résultats avec contenu inapproprié.
    """
    filtered = []
    blocked_count = 0
    
    for result in results:
        url = result.get("url", "") or result.get("link", "")
        title = result.get("title", "")
        snippet = result.get("snippet", "") or result.get("description", "")
        
        # Check domain
        if is_domain_blocked(url):
            blocked_count += 1
            continue
        
        # Check title and snippet
        if contains_blocked_content(title) or contains_blocked_content(snippet):
            blocked_count += 1
            continue
        
        filtered.append(result)
    
    if blocked_count > 0:
        print(f"🛡️ Content Filter: Blocked {blocked_count} inappropriate results")
    
    return filtered


def clean_query(query: str) -> str:
    """
    Nettoie une requête pour éviter les recherches inappropriées.
    Retire les termes explicites.
    """
    cleaned = query
    for keyword in BLOCKED_KEYWORDS[:20]:  # Top dangerous keywords
        cleaned = re.sub(re.escape(keyword), "", cleaned, flags=re.IGNORECASE)
    return cleaned.strip()


# ═══════════════════════════════════════════════════════════════════
# EXPORT
# ═══════════════════════════════════════════════════════════════════

__all__ = [
    "is_domain_blocked",
    "contains_blocked_content", 
    "filter_search_results",
    "clean_query"
]
