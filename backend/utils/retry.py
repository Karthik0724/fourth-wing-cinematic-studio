# backend/utils/retry.py
import asyncio
import functools
from utils.logger import get_logger

logger = get_logger("retry")


def with_retry(max_attempts: int = 3, wait_seconds: float = 5.0):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts:
                        logger.error(
                            "retry_exhausted",
                            func=func.__name__,
                            attempts=max_attempts,
                            error=str(e),
                        )
                        raise
                    wait = wait_seconds * (2 ** (attempt - 1))  # 5s → 10s → 20s
                    logger.warning(
                        "retry_attempt",
                        func=func.__name__,
                        attempt=attempt,
                        next_wait_s=wait,
                        error=str(e),
                    )
                    await asyncio.sleep(wait)
        return wrapper
    return decorator
