"""
Retry handler for API calls
Simple retry logic with exponential backoff
"""
import asyncio
from functools import wraps


def with_retry(max_retries: int = 3, delay: float = 1.0):
    """
    Retry decorator with exponential backoff.
    
    Args:
        max_retries: Maximum number of retry attempts
        delay: Initial delay between retries (doubles each retry)
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        wait_time = delay * (2 ** attempt)
                        await asyncio.sleep(wait_time)
            
            raise last_exception
        
        return wrapper
    return decorator
