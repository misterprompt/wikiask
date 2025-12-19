"""
Circuit Breaker Decorator for AI Providers
Prevents cascading failures by disabling failing services
"""
import functools
import time
from typing import Callable, Any
import logging

logger = logging.getLogger(__name__)


class CircuitBreakerState:
    """Tracks circuit breaker state for services"""
    
    def __init__(self):
        self.failures = {}
        self.last_failure = {}
        self.open_until = {}
        self.threshold = 3
        self.recovery_time = 60  # seconds
    
    def record_failure(self, name: str):
        self.failures[name] = self.failures.get(name, 0) + 1
        self.last_failure[name] = time.time()
        
        if self.failures[name] >= self.threshold:
            self.open_until[name] = time.time() + self.recovery_time
            logger.warning(f"Circuit breaker OPEN for {name}")
    
    def record_success(self, name: str):
        self.failures[name] = 0
        if name in self.open_until:
            del self.open_until[name]
    
    def is_open(self, name: str) -> bool:
        if name not in self.open_until:
            return False
        
        if time.time() > self.open_until[name]:
            # Recovery time passed, allow retry
            del self.open_until[name]
            return False
        
        return True


# Global state
_state = CircuitBreakerState()


def circuit_breaker(name: str):
    """
    Decorator that implements circuit breaker pattern.
    
    Usage:
        @circuit_breaker(name="my_service")
        async def call_service():
            ...
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            if _state.is_open(name):
                logger.debug(f"Circuit open for {name}, skipping")
                raise Exception(f"Circuit breaker open for {name}")
            
            try:
                result = await func(*args, **kwargs)
                _state.record_success(name)
                return result
            except Exception as e:
                _state.record_failure(name)
                raise
        
        return wrapper
    return decorator


def get_circuit_status() -> dict:
    """Get current circuit breaker status"""
    return {
        "failures": dict(_state.failures),
        "open_circuits": list(_state.open_until.keys())
    }
