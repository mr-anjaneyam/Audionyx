import time
from collections import deque


class PerformanceTimer:
    def __init__(self, window_size: int = 120):
        self._frame_times: deque[float] = deque(maxlen=window_size)
        self._last_time: float = time.perf_counter()
        self._start_time: float = time.perf_counter()

    def tick(self) -> float:
        now = time.perf_counter()
        delta = now - self._last_time
        self._last_time = now
        self._frame_times.append(delta)
        return delta

    @property
    def fps(self) -> float:
        if not self._frame_times:
            return 0.0
        avg = sum(self._frame_times) / len(self._frame_times)
        return 1.0 / avg if avg > 0 else 0.0

    @property
    def avg_frame_ms(self) -> float:
        if not self._frame_times:
            return 0.0
        return (sum(self._frame_times) / len(self._frame_times)) * 1000.0

    @property
    def uptime_seconds(self) -> float:
        return time.perf_counter() - self._start_time


class LatencyTracker:
    def __init__(self, window_size: int = 60):
        self._latencies: deque[float] = deque(maxlen=window_size)

    def record(self, latency_ms: float) -> None:
        self._latencies.append(latency_ms)

    @property
    def avg_ms(self) -> float:
        if not self._latencies:
            return 0.0
        return sum(self._latencies) / len(self._latencies)

    @property
    def max_ms(self) -> float:
        if not self._latencies:
            return 0.0
        return max(self._latencies)
