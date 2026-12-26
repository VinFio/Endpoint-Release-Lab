"""Virtual clock separating simulated elapsed time from UTC wall-clock recording time."""
from __future__ import annotations

from datetime import datetime, timezone
import time


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class VirtualClock:
    """Deterministic simulated clock for timeouts, retries, and deadline checks."""

    def __init__(self, start_seconds: float = 0.0) -> None:
        self._sim_seconds: float = float(start_seconds)
        self._wall_start: float = time.perf_counter()

    @property
    def sim_seconds(self) -> float:
        return round(self._sim_seconds, 3)

    @property
    def real_elapsed_ms(self) -> float:
        return round((time.perf_counter() - self._wall_start) * 1000.0, 3)

    def advance(self, seconds: float) -> float:
        if seconds < 0:
            raise ValueError("Virtual clock cannot move backwards")
        self._sim_seconds += float(seconds)
        return self.sim_seconds

    def reset(self, start_seconds: float = 0.0) -> None:
        self._sim_seconds = float(start_seconds)

    def snapshot(self) -> dict[str, object]:
        return {
            "recorded_at_utc": utc_now_iso(),
            "sim_elapsed_seconds": self.sim_seconds,
            "real_elapsed_ms": self.real_elapsed_ms,
        }
