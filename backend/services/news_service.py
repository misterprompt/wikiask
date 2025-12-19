"""
📰 NEWS SERVICE - Actualités du jour avec images
=================================================
Fournit les actualités récentes via NewsAPI et GNews.
"""

import os
import logging
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import httpx

logger = logging.getLogger(__name__)

# Clés API
NEWSAPI_KEY = os.getenv("NEWSAPI_ORG_KEY", "")
GNEWS_KEY = os.getenv("GNEWS_API_KEY", "")

# Cache simple en mémoire (TTL 15 minutes)
_news_cache: Dict[str, Any] = {}
_cache_time: Optional[datetime] = None
CACHE_TTL = 900  # 15 minutes


async def get_top_headlines(
    country: str = "fr",
    category: Optional[str] = None,
    limit: int = 6
) -> List[Dict[str, Any]]:
    """
    Récupère les actualités principales avec images.
    
    Returns:
        List of news articles with: title, description, image, url, source, date
    """
    global _news_cache, _cache_time
    
    cache_key = f"{country}_{category}_{limit}"
    
    # Check cache
    if _cache_time and datetime.now() - _cache_time < timedelta(seconds=CACHE_TTL):
        if cache_key in _news_cache:
            logger.debug(f"📰 News from cache: {len(_news_cache[cache_key])} articles")
            return _news_cache[cache_key]
    
    articles = []
    
    # ════════════════════════════════════════════════════════════════════════
    # SOURCE 1: NewsAPI.org
    # ════════════════════════════════════════════════════════════════════════
    if NEWSAPI_KEY:
        try:
            url = f"https://newsapi.org/v2/top-headlines"
            params = {
                "apiKey": NEWSAPI_KEY,
                "country": country,
                "pageSize": limit + 5,  # Fetch extras in case some don't have images
            }
            if category:
                params["category"] = category
            
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(url, params=params)
                
                if resp.status_code == 200:
                    data = resp.json()
                    
                    for article in data.get("articles", []):
                        # Only include articles with images
                        image_url = article.get("urlToImage")
                        if image_url and image_url.startswith("http"):
                            articles.append({
                                "title": article.get("title", "")[:120],
                                "description": (article.get("description") or "")[:200],
                                "image": image_url,
                                "url": article.get("url", ""),
                                "source": article.get("source", {}).get("name", "News"),
                                "date": article.get("publishedAt", "")[:10],
                                "provider": "newsapi"
                            })
                    
                    logger.info(f"📰 NewsAPI: {len(articles)} articles with images")
                    
        except Exception as e:
            logger.warning(f"NewsAPI error: {e}")
    
    # ════════════════════════════════════════════════════════════════════════
    # SOURCE 2: GNews (backup)
    # ════════════════════════════════════════════════════════════════════════
    if len(articles) < limit and GNEWS_KEY:
        try:
            url = f"https://gnews.io/api/v4/top-headlines"
            params = {
                "token": GNEWS_KEY,
                "lang": "fr" if country == "fr" else "en",
                "max": limit,
            }
            
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(url, params=params)
                
                if resp.status_code == 200:
                    data = resp.json()
                    
                    for article in data.get("articles", []):
                        image_url = article.get("image")
                        if image_url and image_url.startswith("http"):
                            articles.append({
                                "title": article.get("title", "")[:120],
                                "description": (article.get("description") or "")[:200],
                                "image": image_url,
                                "url": article.get("url", ""),
                                "source": article.get("source", {}).get("name", "GNews"),
                                "date": article.get("publishedAt", "")[:10],
                                "provider": "gnews"
                            })
                    
                    logger.info(f"📰 GNews added: {len(data.get('articles', []))} articles")
                    
        except Exception as e:
            logger.warning(f"GNews error: {e}")
    
    # ════════════════════════════════════════════════════════════════════════
    # SOURCE 3: Fallback - Using general search
    # ════════════════════════════════════════════════════════════════════════
    if len(articles) < limit and NEWSAPI_KEY:
        try:
            # Search for general news if headlines failed
            url = f"https://newsapi.org/v2/everything"
            params = {
                "apiKey": NEWSAPI_KEY,
                "q": "actualités OR France OR monde",
                "language": "fr",
                "sortBy": "publishedAt",
                "pageSize": limit,
            }
            
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(url, params=params)
                
                if resp.status_code == 200:
                    data = resp.json()
                    
                    for article in data.get("articles", []):
                        image_url = article.get("urlToImage")
                        if image_url and image_url.startswith("http"):
                            # Avoid duplicates
                            if not any(a["url"] == article.get("url") for a in articles):
                                articles.append({
                                    "title": article.get("title", "")[:120],
                                    "description": (article.get("description") or "")[:200],
                                    "image": image_url,
                                    "url": article.get("url", ""),
                                    "source": article.get("source", {}).get("name", "News"),
                                    "date": article.get("publishedAt", "")[:10],
                                    "provider": "newsapi_search"
                                })
                    
        except Exception as e:
            logger.warning(f"NewsAPI search error: {e}")
    
    # Limit and cache
    articles = articles[:limit]
    _news_cache[cache_key] = articles
    _cache_time = datetime.now()
    
    return articles


async def search_news(
    query: str,
    lang: str = "fr",
    limit: int = 5
) -> List[Dict[str, Any]]:
    """
    Recherche des actualités par mot-clé.
    """
    articles = []
    
    if NEWSAPI_KEY:
        try:
            url = f"https://newsapi.org/v2/everything"
            params = {
                "apiKey": NEWSAPI_KEY,
                "q": query,
                "language": lang,
                "sortBy": "relevancy",
                "pageSize": limit + 3,
            }
            
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(url, params=params)
                
                if resp.status_code == 200:
                    data = resp.json()
                    
                    for article in data.get("articles", []):
                        image_url = article.get("urlToImage")
                        if image_url and image_url.startswith("http"):
                            articles.append({
                                "title": article.get("title", "")[:120],
                                "description": (article.get("description") or "")[:200],
                                "image": image_url,
                                "url": article.get("url", ""),
                                "source": article.get("source", {}).get("name", "News"),
                                "date": article.get("publishedAt", "")[:10],
                            })
                    
        except Exception as e:
            logger.warning(f"News search error: {e}")
    
    return articles[:limit]


# Instance
news_service = {
    "get_headlines": get_top_headlines,
    "search": search_news
}
