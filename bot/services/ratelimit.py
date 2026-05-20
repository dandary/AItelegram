from __future__ import annotations

import time
from collections import defaultdict, deque

from bot.config import RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW


class RateLimiter:
    def __init__(self) -> None:
        self._hits: dict[int, deque[float]] = defaultdict(deque)

    def allow(self, chat_id: int) -> bool:
        now = time.time()
        window_start = now - RATE_LIMIT_WINDOW
        hits = self._hits[chat_id]
        while hits and hits[0] < window_start:
            hits.popleft()
        if len(hits) >= RATE_LIMIT_REQUESTS:
            return False
        hits.append(now)
        return True

    def retry_after_seconds(self, chat_id: int) -> int:
        hits = self._hits[chat_id]
        if not hits:
            return RATE_LIMIT_WINDOW
        wait = RATE_LIMIT_WINDOW - (time.time() - hits[0])
        return max(1, int(wait) + 1)
