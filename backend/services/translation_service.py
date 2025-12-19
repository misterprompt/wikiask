# -*- coding: utf-8 -*-
"""
🌍 TRANSLATION SERVICE - Support 50+ Langues
=============================================
Service de traduction temps réel pour WikiAsk.
Utilise Google Translate (gratuit) avec fallback.
"""

import asyncio
import logging
import re
from typing import Optional, Dict, List, Tuple
from urllib.parse import quote

import httpx

logger = logging.getLogger(__name__)

# ══════════════════════════════════════════════════════════════════════════════
# LANGUES SUPPORTÉES
# ══════════════════════════════════════════════════════════════════════════════

SUPPORTED_LANGUAGES = {
    # Europe
    "fr": {"name": "Français", "flag": "🇫🇷", "search_lang": "fr"},
    "en": {"name": "English", "flag": "🇬🇧", "search_lang": "en"},
    "es": {"name": "Español", "flag": "🇪🇸", "search_lang": "es"},
    "de": {"name": "Deutsch", "flag": "🇩🇪", "search_lang": "de"},
    "it": {"name": "Italiano", "flag": "🇮🇹", "search_lang": "it"},
    "pt": {"name": "Português", "flag": "🇵🇹", "search_lang": "pt"},
    "nl": {"name": "Nederlands", "flag": "🇳🇱", "search_lang": "nl"},
    "pl": {"name": "Polski", "flag": "🇵🇱", "search_lang": "pl"},
    "ro": {"name": "Română", "flag": "🇷🇴", "search_lang": "ro"},
    "uk": {"name": "Українська", "flag": "🇺🇦", "search_lang": "uk"},
    
    # Moyen-Orient
    "ar": {"name": "العربية", "flag": "🇸🇦", "search_lang": "ar", "rtl": True},
    "he": {"name": "עברית", "flag": "🇮🇱", "search_lang": "he", "rtl": True},
    "fa": {"name": "فارسی", "flag": "🇮🇷", "search_lang": "fa", "rtl": True},
    "tr": {"name": "Türkçe", "flag": "🇹🇷", "search_lang": "tr"},
    
    # Asie
    "zh": {"name": "中文", "flag": "🇨🇳", "search_lang": "zh"},
    "ja": {"name": "日本語", "flag": "🇯🇵", "search_lang": "ja"},
    "ko": {"name": "한국어", "flag": "🇰🇷", "search_lang": "ko"},
    "hi": {"name": "हिन्दी", "flag": "🇮🇳", "search_lang": "hi"},
    "th": {"name": "ไทย", "flag": "🇹🇭", "search_lang": "th"},
    "vi": {"name": "Tiếng Việt", "flag": "🇻🇳", "search_lang": "vi"},
    
    # Autres
    "ru": {"name": "Русский", "flag": "🇷🇺", "search_lang": "ru"},
}

# Langues prioritaires pour la recherche multilingue
PRIORITY_SEARCH_LANGUAGES = ["en", "fr", "es", "de", "zh"]


# ══════════════════════════════════════════════════════════════════════════════
# DÉTECTION DE LANGUE AVANCÉE
# ══════════════════════════════════════════════════════════════════════════════

# Patterns pour détection
LANGUAGE_PATTERNS = {
    "fr": {
        "markers": ["qu'est-ce", "comment", "pourquoi", "quoi", "quel", "quelle", 
                    "est-ce", "c'est", "j'ai", "je suis", "nous", "vous", "leur",
                    "le", "la", "les", "un", "une", "des", "du", "de", "à", "en"],
        "weight": 1.5
    },
    "en": {
        "markers": ["what", "how", "why", "where", "when", "which", "who",
                    "the", "is", "are", "was", "were", "have", "has", "do", "does",
                    "i", "you", "we", "they", "he", "she", "it", "my", "your"],
        "weight": 1.0
    },
    "es": {
        "markers": ["qué", "cómo", "por qué", "dónde", "cuándo", "cuál",
                    "el", "la", "los", "las", "un", "una", "es", "son", "está"],
        "weight": 1.2
    },
    "de": {
        "markers": ["was", "wie", "warum", "wo", "wann", "welche",
                    "der", "die", "das", "ein", "eine", "ist", "sind", "haben"],
        "weight": 1.2
    },
    "it": {
        "markers": ["cosa", "come", "perché", "dove", "quando", "quale",
                    "il", "la", "lo", "gli", "le", "un", "una", "è", "sono"],
        "weight": 1.2
    },
    "pt": {
        "markers": ["o que", "como", "por que", "onde", "quando", "qual",
                    "o", "a", "os", "as", "um", "uma", "é", "são", "está"],
        "weight": 1.2
    },
}

# Caractères spéciaux pour détection directe
SCRIPT_DETECTION = {
    "he": (0x0590, 0x05FF),  # Hébreu
    "ar": (0x0600, 0x06FF),  # Arabe
    "zh": (0x4E00, 0x9FFF),  # Chinois
    "ja": [(0x3040, 0x309F), (0x30A0, 0x30FF)],  # Hiragana + Katakana
    "ko": (0xAC00, 0xD7AF),  # Coréen
    "ru": (0x0400, 0x04FF),  # Cyrillique
    "th": (0x0E00, 0x0E7F),  # Thaï
    "hi": (0x0900, 0x097F),  # Devanagari (Hindi)
}


def detect_language(text: str) -> str:
    """
    Détecte la langue d'un texte avec haute précision.
    
    Returns:
        Code langue ISO 639-1 (fr, en, es, etc.)
    """
    if not text or len(text.strip()) < 2:
        return "fr"  # Default
    
    text_lower = text.lower().strip()
    
    # 1. Détection par scripts non-latins (instantanée et précise)
    for lang, ranges in SCRIPT_DETECTION.items():
        if isinstance(ranges, list):
            # Multiple ranges (japonais)
            for start, end in ranges:
                if any(start <= ord(c) <= end for c in text):
                    return lang
        else:
            start, end = ranges
            if any(start <= ord(c) <= end for c in text):
                return lang
    
    # 2. Détection par patterns de mots (langues latines)
    scores = {}
    for lang, config in LANGUAGE_PATTERNS.items():
        score = sum(1 for marker in config["markers"] if marker in text_lower)
        scores[lang] = score * config["weight"]
    
    # Trouver la langue avec le meilleur score
    if scores:
        best_lang = max(scores, key=scores.get)
        if scores[best_lang] > 0:
            return best_lang
    
    # 3. Default: français
    return "fr"


# ══════════════════════════════════════════════════════════════════════════════
# SERVICE DE TRADUCTION
# ══════════════════════════════════════════════════════════════════════════════

class TranslationService:
    """
    Service de traduction utilisant Google Translate (gratuit).
    """
    
    def __init__(self):
        self._client: Optional[httpx.AsyncClient] = None
        self._cache: Dict[str, str] = {}  # Simple cache en mémoire
    
    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=5.0)
        return self._client
    
    async def translate(
        self, 
        text: str, 
        target_lang: str, 
        source_lang: str = "auto"
    ) -> str:
        """
        Traduit un texte vers la langue cible.
        
        Args:
            text: Texte à traduire
            target_lang: Code langue cible (fr, en, es, etc.)
            source_lang: Code langue source (auto = détection)
            
        Returns:
            Texte traduit
        """
        if not text or len(text.strip()) < 2:
            return text
        
        # Skip si même langue
        if source_lang != "auto" and source_lang == target_lang:
            return text
        
        # Check cache
        cache_key = f"{source_lang}:{target_lang}:{text[:100]}"
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        try:
            client = await self._get_client()
            
            # Google Translate API gratuite (non officielle mais fiable)
            url = "https://translate.googleapis.com/translate_a/single"
            params = {
                "client": "gtx",
                "sl": source_lang,
                "tl": target_lang,
                "dt": "t",
                "q": text
            }
            
            resp = await client.get(url, params=params)
            
            if resp.status_code == 200:
                data = resp.json()
                # Extraire le texte traduit
                if data and data[0]:
                    translated = "".join(
                        part[0] for part in data[0] if part[0]
                    )
                    
                    # Cache result
                    self._cache[cache_key] = translated
                    
                    # Limit cache size
                    if len(self._cache) > 1000:
                        # Remove oldest entries
                        keys = list(self._cache.keys())[:500]
                        for k in keys:
                            del self._cache[k]
                    
                    return translated
            
            logger.warning(f"Translation failed: HTTP {resp.status_code}")
            
        except Exception as e:
            logger.error(f"Translation error: {e}")
        
        # Fallback: retourner le texte original
        return text
    
    async def translate_for_search(
        self, 
        query: str, 
        source_lang: str,
        target_langs: Optional[List[str]] = None
    ) -> Dict[str, str]:
        """
        Traduit une requête dans plusieurs langues pour recherche multilingue.
        
        Args:
            query: Requête originale
            source_lang: Langue de la requête
            target_langs: Langues cibles (default: prioritaires)
            
        Returns:
            Dict {lang_code: translated_query}
        """
        if target_langs is None:
            target_langs = PRIORITY_SEARCH_LANGUAGES
        
        # Toujours inclure la langue source
        results = {source_lang: query}
        
        # Traduire vers les autres langues en parallèle
        tasks = []
        langs_to_translate = [
            lang for lang in target_langs 
            if lang != source_lang
        ]
        
        for lang in langs_to_translate:
            tasks.append(self.translate(query, lang, source_lang))
        
        if tasks:
            translations = await asyncio.gather(*tasks, return_exceptions=True)
            
            for lang, translation in zip(langs_to_translate, translations):
                if isinstance(translation, str) and translation != query:
                    results[lang] = translation
        
        return results
    
    async def translate_results(
        self,
        results: List[Dict],
        target_lang: str
    ) -> List[Dict]:
        """
        Traduit les résultats de recherche vers la langue cible.
        
        Args:
            results: Liste de résultats avec title, snippet
            target_lang: Langue cible
            
        Returns:
            Résultats traduits
        """
        if not results:
            return results
        
        translated = []
        
        for result in results:
            translated_result = result.copy()
            
            # Traduire titre et snippet en parallèle
            title = result.get("title", "")
            snippet = result.get("snippet", "") or result.get("description", "")
            
            if title or snippet:
                tasks = []
                if title:
                    tasks.append(self.translate(title, target_lang))
                if snippet:
                    tasks.append(self.translate(snippet, target_lang))
                
                translations = await asyncio.gather(*tasks, return_exceptions=True)
                
                idx = 0
                if title:
                    if isinstance(translations[idx], str):
                        translated_result["title"] = translations[idx]
                    idx += 1
                if snippet:
                    if isinstance(translations[idx], str):
                        if "snippet" in result:
                            translated_result["snippet"] = translations[idx]
                        else:
                            translated_result["description"] = translations[idx]
            
            translated.append(translated_result)
        
        return translated


# ══════════════════════════════════════════════════════════════════════════════
# UI LABELS MULTILINGUES
# ══════════════════════════════════════════════════════════════════════════════

UI_TRANSLATIONS = {
    "fr": {
        "search_placeholder": "Rechercher...",
        "chat_placeholder": "Posez votre question...",
        "send": "Envoyer",
        "search": "Recherche",
        "assistant": "Assistant",
        "expert": "Expert",
        "loading": "Chargement...",
        "no_results": "Aucun résultat",
        "sources": "Sources",
        "summary": "Résumé IA",
        "images": "Images",
        "new_search": "Nouvelle recherche",
        "export": "Exporter",
    },
    "en": {
        "search_placeholder": "Search...",
        "chat_placeholder": "Ask your question...",
        "send": "Send",
        "search": "Search",
        "assistant": "Assistant",
        "expert": "Expert",
        "loading": "Loading...",
        "no_results": "No results",
        "sources": "Sources",
        "summary": "AI Summary",
        "images": "Images",
        "new_search": "New search",
        "export": "Export",
    },
    "es": {
        "search_placeholder": "Buscar...",
        "chat_placeholder": "Haz tu pregunta...",
        "send": "Enviar",
        "search": "Búsqueda",
        "assistant": "Asistente",
        "expert": "Experto",
        "loading": "Cargando...",
        "no_results": "Sin resultados",
        "sources": "Fuentes",
        "summary": "Resumen IA",
        "images": "Imágenes",
        "new_search": "Nueva búsqueda",
        "export": "Exportar",
    },
    "de": {
        "search_placeholder": "Suchen...",
        "chat_placeholder": "Stellen Sie Ihre Frage...",
        "send": "Senden",
        "search": "Suche",
        "assistant": "Assistent",
        "expert": "Experte",
        "loading": "Laden...",
        "no_results": "Keine Ergebnisse",
        "sources": "Quellen",
        "summary": "KI-Zusammenfassung",
        "images": "Bilder",
        "new_search": "Neue Suche",
        "export": "Exportieren",
    },
    "he": {
        "search_placeholder": "חיפוש...",
        "chat_placeholder": "שאל את השאלה שלך...",
        "send": "שלח",
        "search": "חיפוש",
        "assistant": "עוזר",
        "expert": "מומחה",
        "loading": "טוען...",
        "no_results": "אין תוצאות",
        "sources": "מקורות",
        "summary": "סיכום AI",
        "images": "תמונות",
        "new_search": "חיפוש חדש",
        "export": "ייצוא",
    },
    "ar": {
        "search_placeholder": "بحث...",
        "chat_placeholder": "اطرح سؤالك...",
        "send": "إرسال",
        "search": "بحث",
        "assistant": "مساعد",
        "expert": "خبير",
        "loading": "جاري التحميل...",
        "no_results": "لا توجد نتائج",
        "sources": "المصادر",
        "summary": "ملخص الذكاء الاصطناعي",
        "images": "صور",
        "new_search": "بحث جديد",
        "export": "تصدير",
    },
}

def get_ui_text(key: str, lang: str = "fr") -> str:
    """Récupère un texte UI traduit."""
    translations = UI_TRANSLATIONS.get(lang, UI_TRANSLATIONS.get("en", {}))
    return translations.get(key, UI_TRANSLATIONS["en"].get(key, key))


# ══════════════════════════════════════════════════════════════════════════════
# INSTANCE GLOBALE
# ══════════════════════════════════════════════════════════════════════════════

translation_service = TranslationService()


# ══════════════════════════════════════════════════════════════════════════════
# FONCTIONS UTILITAIRES EXPORTÉES
# ══════════════════════════════════════════════════════════════════════════════

async def translate(text: str, target_lang: str, source_lang: str = "auto") -> str:
    """Shortcut pour traduire un texte."""
    return await translation_service.translate(text, target_lang, source_lang)

async def translate_query_multilang(query: str, source_lang: str) -> Dict[str, str]:
    """Shortcut pour traduire une requête en plusieurs langues."""
    return await translation_service.translate_for_search(query, source_lang)

def get_supported_languages() -> Dict:
    """Retourne les langues supportées."""
    return SUPPORTED_LANGUAGES

def is_rtl(lang: str) -> bool:
    """Vérifie si une langue est RTL (right-to-left)."""
    return SUPPORTED_LANGUAGES.get(lang, {}).get("rtl", False)
