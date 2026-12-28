import os
import time
from collections import defaultdict

import redis


class RateLimiter:
    def __init__(self):
        url = os.getenv("REDIS_URL")
        self.redis = redis.Redis.from_url(url, decode_responses=True) if url else None
        self.local = defaultdict(list)

    def allow(self, key: str, limit: int, window_seconds: int) -> bool:
        if self.redis:
            script = """
            local current = redis.call('INCR', KEYS[1])
            if current == 1 then redis.call('PEXPIRE', KEYS[1], ARGV[1]) end
            return current
            """
            current = int(self.redis.eval(script, 1, f"ratelimit:{key}", window_seconds * 1000))
            return current <= limit

        now = time.monotonic()
        cutoff = now - window_seconds
        entries = [timestamp for timestamp in self.local[key] if timestamp > cutoff]
        entries.append(now)
        self.local[key] = entries
        return len(entries) <= limit
