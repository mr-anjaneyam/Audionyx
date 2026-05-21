from audionyx.utils.math_utils import (
    clamp,
    lerp,
    palette_lookup,
    normalize,
    rolling_max_update,
    apply_silence_gate,
)
from audionyx.utils.timers import PerformanceTimer, LatencyTracker


class TestMathUtils:
    def test_clamp_within_range(self):
        assert clamp(128) == 128

    def test_clamp_below(self):
        assert clamp(-10) == 0

    def test_clamp_above(self):
        assert clamp(300) == 255

    def test_lerp_midpoint(self):
        assert lerp(0, 100, 0.5) == 50.0

    def test_lerp_endpoints(self):
        assert lerp(10, 20, 0.0) == 10.0
        assert lerp(10, 20, 1.0) == 20.0

    def test_palette_lookup_edges(self):
        r, g, b = palette_lookup(0.0)
        assert (r, g, b) == (0, 0, 20)

        r, g, b = palette_lookup(1.0)
        assert (r, g, b) == (255, 255, 220)

    def test_palette_lookup_clamped(self):
        r, g, b = palette_lookup(-0.5)
        assert (r, g, b) == (0, 0, 20)

        r, g, b = palette_lookup(1.5)
        assert (r, g, b) == (255, 255, 220)

    def test_normalize(self):
        assert normalize(500, 1000) == 0.5
        assert normalize(0, 0) == 0.0

    def test_rolling_max_update_decay(self):
        val = rolling_max_update(1000, 500, decay=0.995)
        assert val == 1000 * 0.995

    def test_rolling_max_update_new_peak(self):
        val = rolling_max_update(1000, 1500, decay=0.995)
        assert val == 1500

    def test_silence_gate_silent(self):
        assert apply_silence_gate(5, 5, 5) == (0, 0, 0)

    def test_silence_gate_not_silent(self):
        assert apply_silence_gate(100, 50, 30) == (100, 50, 30)


class TestPerformanceTimer:
    def test_fps_after_ticks(self):
        timer = PerformanceTimer()
        for _ in range(10):
            timer.tick()
        assert timer.fps > 0

    def test_avg_frame_ms(self):
        timer = PerformanceTimer()
        timer.tick()
        timer.tick()
        assert timer.avg_frame_ms >= 0


class TestLatencyTracker:
    def test_record_and_avg(self):
        tracker = LatencyTracker()
        tracker.record(10.0)
        tracker.record(20.0)
        assert tracker.avg_ms == 15.0

    def test_max(self):
        tracker = LatencyTracker()
        tracker.record(5.0)
        tracker.record(15.0)
        tracker.record(10.0)
        assert tracker.max_ms == 15.0

    def test_empty(self):
        tracker = LatencyTracker()
        assert tracker.avg_ms == 0.0
        assert tracker.max_ms == 0.0
