"""
redis_manager.py - Real Redis Data Source Manager (redis-py)
============================================================
Connects to a real Redis server (Memurai Redis-compatible service on Windows 11
locally, and official Redis service in GitHub Actions CI) for reusable test
values, dynamic session credentials, account references, and cached datasets.
"""

import json
from typing import Any, Dict, Optional

import redis

from utilities.config import Config


class RedisManager:
    """Manages key-value and hash operations against a real Redis server."""

    KEY_PREFIX = "parabank:"

    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        db: Optional[int] = None,
        password: Optional[str] = None,
    ):
        self.host = host or Config.REDIS_HOST
        self.port = int(port or Config.REDIS_PORT)
        self.db = int(Config.REDIS_DB if db is None else db)
        self.password = Config.REDIS_PASSWORD if password is None else password
        self._client: Optional[redis.Redis] = None

    def connect(self) -> redis.Redis:
        """Create and verify a connection to Redis."""
        if self._client is not None:
            try:
                self._client.ping()
                return self._client
            except redis.RedisError:
                self._client = None

        try:
            client = redis.Redis(
                host=self.host,
                port=self.port,
                db=self.db,
                password=self.password,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
            )
            client.ping()
            self._client = client
            return self._client
        except redis.RedisError as exc:
            raise ConnectionError(
                f"Unable to connect to Redis at {self.host}:{self.port} (db={self.db}). "
                "Verify that the Redis / Memurai service is running. "
                f"Details: {exc}"
            ) from exc

    def close(self) -> None:
        """Close the Redis client connection."""
        if self._client is not None:
            try:
                self._client.close()
            finally:
                self._client = None

    def _prefixed(self, key: str) -> str:
        return key if key.startswith(self.KEY_PREFIX) else f"{self.KEY_PREFIX}{key}"

    @staticmethod
    def _serialize(value: Any) -> str:
        if isinstance(value, (dict, list, bool)):
            return json.dumps(value)
        return str(value)

    @staticmethod
    def _deserialize(raw: Optional[str], default: Any = None) -> Any:
        if raw is None:
            return default
        if raw.startswith("{") or raw.startswith("[") or raw in {"true", "false"}:
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                return raw
        return raw

    def set_value(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Store a value in Redis, optionally with an expiration TTL in seconds."""
        client = self.connect()
        namespaced = self._prefixed(key)
        serialized = self._serialize(value)
        try:
            if ttl is not None:
                return bool(client.setex(namespaced, int(ttl), serialized))
            return bool(client.set(namespaced, serialized))
        except redis.RedisError as exc:
            raise RuntimeError(f"Redis set_value failed for key '{namespaced}': {exc}") from exc

    def get_value(self, key: str, default: Any = None) -> Any:
        """Retrieve a value by key from Redis, returning `default` if absent."""
        client = self.connect()
        namespaced = self._prefixed(key)
        try:
            raw = client.get(namespaced)
            return self._deserialize(raw, default=default)
        except redis.RedisError as exc:
            raise RuntimeError(f"Redis get_value failed for key '{namespaced}': {exc}") from exc

    def update_value(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Update an existing key in Redis (or create it if missing)."""
        return self.set_value(key, value, ttl=ttl)

    def delete_key(self, key: str) -> int:
        """Delete a key from Redis and return the count of removed keys."""
        client = self.connect()
        namespaced = self._prefixed(key)
        try:
            return int(client.delete(namespaced))
        except redis.RedisError as exc:
            raise RuntimeError(f"Redis delete_key failed for key '{namespaced}': {exc}") from exc

    def exists(self, key: str) -> bool:
        """Return True if a key exists in Redis."""
        client = self.connect()
        namespaced = self._prefixed(key)
        return bool(client.exists(namespaced))

    def delete_by_prefix(self, prefix: str) -> int:
        """Delete all keys matching a given prefix."""
        client = self.connect()
        pattern = f"{self._prefixed(prefix)}*"
        keys = list(client.scan_iter(match=pattern))
        if not keys:
            return 0
        return int(client.delete(*keys))

    def seed_reusable_test_data(self) -> Dict[str, Any]:
        """
        Populate reusable, frequently accessed test configuration and expected
        assertion constants in Redis for live test execution.
        """
        defaults = {
            "reusable:expected_registration_success": "Your account was created successfully. You are now logged in.",
            "reusable:default_savings_type": "SAVINGS",
            "reusable:default_checking_type": "CHECKING",
            "reusable:default_transfer_amount": "50.00",
            "reusable:customer_care_success_keyword": "Thank you",
        }
        for key, value in defaults.items():
            self.set_value(key, value)
        return defaults
