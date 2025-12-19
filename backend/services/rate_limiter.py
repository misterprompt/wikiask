"""
🚦 RATE LIMITING
================
Protection contre les abus et surcharge.
Simple, efficace, basé sur IP.
"""

import time
from collections import defaultdict
from typing import Dict, Tuple
from fastapi import Request, HTTPException
from functools import wraps


class RateLimiter:
    """
    Rate limiter simple en mémoire.
    Pour production avec multi-instances, utiliser Redis.
    """
    
    def __init__(self):
        # {ip: [(timestamp, count)]}
        self.requests: Dict[str, list] = defaultdict(list)
        
        # Limites par endpoint type
        self.limits = {
            "chat": (30, 60),      # 30 requêtes par minute
            "search": (20, 60),    # 20 requêtes par minute
            "deep_search": (5, 60), # 5 requêtes par minute (plus lourd)
            "default": (60, 60)     # 60 requêtes par minute par défaut
        }
    
    def _cleanup_old_requests(self, ip: str, window_seconds: int):
        """Supprime les requêtes plus vieilles que la fenêtre."""
        now = time.time()
        self.requests[ip] = [
            ts for ts in self.requests[ip]
            if now - ts < window_seconds
        ]
    
    def is_allowed(self, ip: str, endpoint_type: str = "default") -> Tuple[bool, dict]:
        """
        Vérifie si la requête est autorisée.
        Retourne (allowed, info).
        """
        limit, window = self.limits.get(endpoint_type, self.limits["default"])
        
        # Cleanup vieilles entrées
        self._cleanup_old_requests(ip, window)
        
        current_count = len(self.requests[ip])
        remaining = max(0, limit - current_count - 1)
        
        info = {
            "limit": limit,
            "remaining": remaining,
            "reset_in": window,
            "endpoint_type": endpoint_type
        }
        
        if current_count >= limit:
            return False, info
        
        # Ajouter cette requête
        self.requests[ip].append(time.time())
        return True, info
    
    def get_client_ip(self, request: Request) -> str:
        """Extrait l'IP client de la requête."""
        # Check X-Forwarded-For header (derrière proxy)
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        
        # Check X-Real-IP
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fallback sur client direct
        return request.client.host if request.client else "unknown"


# Instance globale
rate_limiter = RateLimiter()


def check_rate_limit(endpoint_type: str = "default"):
    """
    Décorateur pour vérifier le rate limit.
    Usage: @check_rate_limit("chat")
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            ip = rate_limiter.get_client_ip(request)
            allowed, info = rate_limiter.is_allowed(ip, endpoint_type)
            
            if not allowed:
                raise HTTPException(
                    status_code=429,
                    detail={
                        "error": "Trop de requêtes",
                        "message": f"Limite atteinte ({info['limit']}/min). Réessayez dans {info['reset_in']}s.",
                        "retry_after": info["reset_in"]
                    },
                    headers={"Retry-After": str(info["reset_in"])}
                )
            
            return await func(request, *args, **kwargs)
        return wrapper
    return decorator


# Middleware simple pour FastAPI
async def rate_limit_middleware(request: Request, call_next):
    """
    Middleware de rate limiting global.
    À ajouter dans main.py si souhaité.
    """
    # Détermine le type d'endpoint
    path = request.url.path
    if "/chat" in path:
        endpoint_type = "chat"
    elif "/deep-search" in path:
        endpoint_type = "deep_search"
    elif "/search" in path:
        endpoint_type = "search"
    else:
        endpoint_type = "default"
    
    ip = rate_limiter.get_client_ip(request)
    allowed, info = rate_limiter.is_allowed(ip, endpoint_type)
    
    if not allowed:
        from fastapi.responses import JSONResponse
        return JSONResponse(
            status_code=429,
            content={
                "error": "Trop de requêtes",
                "message": f"Limite atteinte ({info['limit']}/min)",
                "retry_after": info["reset_in"]
            },
            headers={"Retry-After": str(info["reset_in"])}
        )
    
    response = await call_next(request)
    
    # Ajouter headers de rate limit
    response.headers["X-RateLimit-Limit"] = str(info["limit"])
    response.headers["X-RateLimit-Remaining"] = str(info["remaining"])
    
    return response
