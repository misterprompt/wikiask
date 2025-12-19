# -*- coding: utf-8 -*-
"""
⚡ CACHE ULTRA-RAPIDE
====================
Cache en mémoire pour accélérer les réponses.
- TTL configurable
- Auto-nettoyage
- Stats intégrées
"""

import asyncio
import time
import hashlib
import logging
from typing import Dict, Any, Optional
from collections import OrderedDict
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class CacheEntry:
    value: Any
    expires_at: float
    hits: int = 0

class UltraCache:
    """Cache en mémoire ultra-rapide avec TTL."""
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 300):
        self.cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self.max_size = max_size
        self.default_ttl = default_ttl
        self.stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
            "evictions": 0
        }
        logger.info(f"⚡ UltraCache initialized: max_size={max_size}, ttl={default_ttl}s")
    
    def _make_key(self, key: str) -> str:
        """Crée une clé hachée."""
        return hashlib.md5(key.encode()).hexdigest()[:16]
    
    def _cleanup_expired(self):
        """Supprime les entrées expirées."""
        now = time.time()
        expired = [k for k, v in self.cache.items() if v.expires_at < now]
        for k in expired:
            del self.cache[k]
            self.stats["evictions"] += 1
    
    def _evict_oldest(self):
        """Évince les entrées les plus anciennes si max_size atteint."""
        while len(self.cache) >= self.max_size:
            self.cache.popitem(last=False)
            self.stats["evictions"] += 1
    
    def get(self, key: str) -> Optional[Any]:
        """Récupère une valeur du cache."""
        hashed_key = self._make_key(key)
        
        if hashed_key in self.cache:
            entry = self.cache[hashed_key]
            
            if entry.expires_at > time.time():
                entry.hits += 1
                self.stats["hits"] += 1
                # Move to end (LRU)
                self.cache.move_to_end(hashed_key)
                logger.debug(f"⚡ Cache HIT: {key[:30]}...")
                return entry.value
            else:
                # Expired
                del self.cache[hashed_key]
        
        self.stats["misses"] += 1
        logger.debug(f"❌ Cache MISS: {key[:30]}...")
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Stocke une valeur dans le cache."""
        self._cleanup_expired()
        self._evict_oldest()
        
        hashed_key = self._make_key(key)
        ttl = ttl or self.default_ttl
        
        self.cache[hashed_key] = CacheEntry(
            value=value,
            expires_at=time.time() + ttl
        )
        self.stats["sets"] += 1
        logger.debug(f"✅ Cache SET: {key[:30]}... (ttl={ttl}s)")
    
    def delete(self, key: str):
        """Supprime une entrée."""
        hashed_key = self._make_key(key)
        if hashed_key in self.cache:
            del self.cache[hashed_key]
    
    def clear(self):
        """Vide le cache."""
        self.cache.clear()
        logger.info("🧹 Cache cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Retourne les statistiques du cache."""
        total = self.stats["hits"] + self.stats["misses"]
        hit_rate = (self.stats["hits"] / total * 100) if total > 0 else 0
        
        return {
            **self.stats,
            "size": len(self.cache),
            "max_size": self.max_size,
            "hit_rate": f"{hit_rate:.1f}%"
        }


# ══════════════════════════════════════════════════════════════════════════════
# CACHE GLOBAL
# ══════════════════════════════════════════════════════════════════════════════

# Cache pour les recherches (5 min)
search_cache = UltraCache(max_size=500, default_ttl=300)

# Cache pour les APIs (10 min)
api_cache = UltraCache(max_size=200, default_ttl=600)

# Cache pour les synthèses IA (30 min)
ai_cache = UltraCache(max_size=100, default_ttl=1800)


# ══════════════════════════════════════════════════════════════════════════════
# DÉCORATEUR CACHE
# ══════════════════════════════════════════════════════════════════════════════

def cached(cache: UltraCache, ttl: Optional[int] = None):
    """Décorateur pour cacher les résultats d'une fonction async."""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # Créer la clé de cache
            key = f"{func.__name__}:{str(args)}:{str(sorted(kwargs.items()))}"
            
            # Vérifier le cache
            cached_result = cache.get(key)
            if cached_result is not None:
                return cached_result
            
            # Exécuter la fonction
            result = await func(*args, **kwargs)
            
            # Stocker dans le cache
            if result is not None:
                cache.set(key, result, ttl)
            
            return result
        return wrapper
    return decorator


# ══════════════════════════════════════════════════════════════════════════════
# EXPORT
# ══════════════════════════════════════════════════════════════════════════════

__all__ = ["search_cache", "api_cache", "ai_cache", "cached", "UltraCache"]
