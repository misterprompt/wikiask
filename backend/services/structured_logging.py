"""
📊 STRUCTURED LOGGING
=====================
Logs JSON structurés pour monitoring et debug.
"""

import logging
import json
import time
from datetime import datetime
from typing import Optional, Dict, Any
from functools import wraps
import uuid


class StructuredLogger:
    """Logger structuré en JSON pour monitoring."""
    
    def __init__(self, name: str = "wikiask"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # Handler console avec format JSON
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter('%(message)s'))
            self.logger.addHandler(handler)
    
    def _log(self, level: str, event: str, **kwargs):
        """Log structuré en JSON."""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": level,
            "event": event,
            **kwargs
        }
        
        # Clean None values
        log_entry = {k: v for k, v in log_entry.items() if v is not None}
        
        log_method = getattr(self.logger, level.lower(), self.logger.info)
        log_method(json.dumps(log_entry, ensure_ascii=False, default=str))
    
    def info(self, event: str, **kwargs):
        self._log("INFO", event, **kwargs)
    
    def error(self, event: str, **kwargs):
        self._log("ERROR", event, **kwargs)
    
    def warning(self, event: str, **kwargs):
        self._log("WARNING", event, **kwargs)
    
    def debug(self, event: str, **kwargs):
        self._log("DEBUG", event, **kwargs)
    
    # === Méthodes spécifiques ===
    
    def log_request(
        self,
        endpoint: str,
        method: str = "GET",
        query: str = None,
        lang: str = None,
        request_id: str = None
    ):
        """Log une requête entrante."""
        self.info(
            "request_received",
            request_id=request_id or str(uuid.uuid4())[:8],
            endpoint=endpoint,
            method=method,
            query=query[:100] if query else None,
            lang=lang
        )
    
    def log_response(
        self,
        endpoint: str,
        status: int,
        latency_ms: float,
        request_id: str = None,
        result_count: int = None
    ):
        """Log une réponse."""
        self.info(
            "response_sent",
            request_id=request_id,
            endpoint=endpoint,
            status=status,
            latency_ms=round(latency_ms, 1),
            result_count=result_count
        )
    
    def log_api_call(
        self,
        api_name: str,
        success: bool,
        latency_ms: float,
        error: str = None
    ):
        """Log un appel API externe."""
        level = "INFO" if success else "WARNING"
        self._log(
            level,
            "external_api_call",
            api=api_name,
            success=success,
            latency_ms=round(latency_ms, 1),
            error=error
        )
    
    def log_ai_call(
        self,
        provider: str,
        tokens_used: int = None,
        latency_ms: float = None,
        success: bool = True
    ):
        """Log un appel IA."""
        self.info(
            "ai_provider_call",
            provider=provider,
            tokens=tokens_used,
            latency_ms=round(latency_ms, 1) if latency_ms else None,
            success=success
        )
    
    def log_search(
        self,
        query: str,
        mode: str,  # "quick" ou "deep"
        result_count: int,
        latency_ms: float,
        sources: list = None
    ):
        """Log une recherche complète."""
        self.info(
            "search_completed",
            query=query[:100],
            mode=mode,
            result_count=result_count,
            latency_ms=round(latency_ms, 1),
            source_types=list(set(s.get("source") for s in (sources or []) if s.get("source")))
        )


def timed_operation(operation_name: str):
    """Décorateur pour mesurer et logger le temps d'exécution."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start = time.time()
            try:
                result = await func(*args, **kwargs)
                latency = (time.time() - start) * 1000
                structured_logger.info(
                    "operation_completed",
                    operation=operation_name,
                    latency_ms=round(latency, 1),
                    success=True
                )
                return result
            except Exception as e:
                latency = (time.time() - start) * 1000
                structured_logger.error(
                    "operation_failed",
                    operation=operation_name,
                    latency_ms=round(latency, 1),
                    error=str(e)
                )
                raise
        return wrapper
    return decorator


# Instance globale
structured_logger = StructuredLogger()
