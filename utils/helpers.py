"""
utils/helpers.py
General-purpose helper utilities.
"""
import re
import time
import hashlib
import unicodedata
from functools import wraps
from typing import Callable, Any


def slugify(text: str) -> str:
    """Convert text to a GitHub-safe repo slug."""
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    text = re.sub(r"^-+|-+$", "", text)
    return text[:80] if len(text) > 80 else text


def unique_id(base: str) -> str:
    """Generate a short unique suffix from a string."""
    ts = str(time.time()).encode()
    h = hashlib.md5(base.encode() + ts).hexdigest()[:6]
    return h


def retry(max_attempts: int = 3, delay: float = 2.0, exceptions=(Exception,)):
    """Decorator: retry on failure with exponential backoff."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exc = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exc = e
                    if attempt < max_attempts:
                        wait = delay * (2 ** (attempt - 1))
                        time.sleep(wait)
            raise last_exc
        return wrapper
    return decorator


def truncate(text: str, max_len: int = 120, suffix: str = "...") -> str:
    """Truncate text to max_len characters."""
    if len(text) <= max_len:
        return text
    return text[: max_len - len(suffix)] + suffix


def sanitize_filename(name: str) -> str:
    """Remove characters unsafe for filenames."""
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip()


def format_duration(seconds: float) -> str:
    """Convert seconds to human-readable duration."""
    if seconds < 60:
        return f"{seconds:.0f}s"
    elif seconds < 3600:
        return f"{seconds / 60:.1f}m"
    return f"{seconds / 3600:.1f}h"
