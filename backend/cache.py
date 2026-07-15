# backend/cache.py
import time
from threading import Lock


class TTLCache:
    def __init__(self, ttl_seconds: int = 300):  # デフォルト5分
        self.ttl = ttl_seconds
        self._store: dict[str, tuple] = {}
        self._lock = Lock()

    def get(self, key: str):
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            value, expires_at = entry
            if time.time() > expires_at:      # 期限切れなら破棄
                del self._store[key]
                return None
            return value

    def set(self, key: str, value):
        with self._lock:
            self._store[key] = (value, time.time() + self.ttl)

    def clear(self):
        with self._lock:
            self._store.clear()


events_cache = TTLCache(ttl_seconds=300)