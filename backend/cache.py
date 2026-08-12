# backend/cache.py
import time
from threading import Lock

"""バックエンドで一時的にデータを保存しておく「TTL付きキャッシュ」
保存データの有効期限: デフォルト5分（300秒）"""
class TTLCache:
    def __init__(self, ttl_seconds: int = 300):  # デフォルト5分
        self.ttl = ttl_seconds
        self._store: dict[str, tuple] = {}
        self._lock = Lock()

    def get(self, key: str):
        """データを取得。期限切れなら None を返す。"""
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
        """データを保存。期限切れは自動で破棄される。"""
        with self._lock:
            self._store[key] = (value, time.time() + self.ttl)

    def clear(self):
        """キャッシュをクリアする。"""
        with self._lock:
            self._store.clear()


events_cache = TTLCache(ttl_seconds=300)