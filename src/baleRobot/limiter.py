"""Optional client-side pacing, shared safely between event loops."""

import asyncio
import math
import threading
import time


class RateLimiter:
    def __init__(self, per_second: float) -> None:
        if not math.isfinite(per_second) or per_second <= 0:
            raise ValueError("Expected a positive finite rate")
        self._interval = 1 / per_second
        self._lock = threading.Lock()
        self._next = 0.0

    async def acquire(self) -> None:
        while True:
            with self._lock:
                now = time.monotonic()
                delay = self._next - now
                if delay <= 0:
                    self._next = now + self._interval
                    return
            await asyncio.sleep(delay)
