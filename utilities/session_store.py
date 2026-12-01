"""
session_store.py - Redis-Backed Session & Reusable Test Data Store
===================================================================
Stores and retrieves dynamic session data (such as newly registered
usernames, passwords, customer profiles, and active account numbers)
using the real Redis server via `RedisManager`.
"""

from typing import Any, Optional

from data_sources.redis_manager import RedisManager


class SessionStore:
    """
    Facade over `RedisManager` preserving static get/set/clear/has helpers
    while persisting session values inside real Redis (`parabank:session:*`).
    """

    _manager: Optional[RedisManager] = None

    @classmethod
    def _redis(cls) -> RedisManager:
        if cls._manager is None:
            cls._manager = RedisManager()
        return cls._manager

    @staticmethod
    def set(key: str, value: Any) -> None:
        """Store a session value in Redis under `parabank:session:<key>`."""
        SessionStore._redis().set_value(f"session:{key}", value)

    @staticmethod
    def get(key: str, default: Any = None) -> Any:
        """Retrieve a session value from Redis, or `default` if missing."""
        return SessionStore._redis().get_value(f"session:{key}", default=default)

    @staticmethod
    def clear() -> None:
        """Remove all session keys from Redis."""
        SessionStore._redis().delete_by_prefix("session:")

    @staticmethod
    def has(key: str) -> bool:
        """Return True if the session key exists in Redis."""
        return SessionStore._redis().exists(f"session:{key}")
