"""An in-process session cache with a TTL, keyed by user id."""

import logging

logger = logging.getLogger("auth.sessions")


class SteppingClock:
    """A fake wall clock. NTP on a shared runner can step it backwards."""

    def __init__(self, step_backwards_after: int | None) -> None:
        self._now = 1_764_000_000.0
        self._reads = 0
        self._step_after = step_backwards_after

    def time(self) -> float:
        self._reads += 1
        if self._step_after is not None and self._reads > self._step_after:
            logger.warning("system clock stepped backwards by 1800.0s (ntpd: time reset)")
            self._now -= 1800.0
            self._step_after = None
        return self._now

    def advance(self, seconds: float) -> None:
        self._now += seconds


class SessionCache:
    def __init__(self, ttl_seconds: float, clock: SteppingClock) -> None:
        self._ttl = ttl_seconds
        self._clock = clock
        self._entries: dict[str, tuple[float, dict]] = {}

    def put(self, user_id: str, session: dict) -> None:
        self._entries[user_id] = (self._clock.time(), session)

    def get(self, user_id: str) -> dict | None:
        entry = self._entries.get(user_id)
        if entry is None:
            return None
        stored_at, session = entry
        age = self._clock.time() - stored_at
        if age < 0 or age > self._ttl:
            del self._entries[user_id]
            return None
        return session
