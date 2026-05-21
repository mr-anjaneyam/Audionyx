from audionyx.visualizers.registry import get_visualizer, list_visualizers, register_visualizer
from audionyx.visualizers.base import BaseVisualizer
from audionyx.audio.filters import NormalizedAudio

import pytest


class TestVisualizerRegistry:
    def test_list_visualizers_returns_all(self):
        visualizers = list_visualizers()
        names = [v["name"] for v in visualizers]

        assert "spectrum" in names
        assert "pulse" in names
        assert "ambient" in names
        assert "rainbow" in names
        assert "beats" in names

    def test_get_known_visualizer(self):
        viz = get_visualizer("spectrum")
        assert viz.name == "spectrum"

    def test_get_unknown_raises(self):
        with pytest.raises(ValueError, match="Unknown visualizer"):
            get_visualizer("nonexistent_mode")

    def test_register_custom_visualizer(self):
        class CustomViz(BaseVisualizer):
            name = "custom_test"
            description = "Test"

            def render(self, audio: NormalizedAudio) -> tuple[int, int, int]:
                return (0, 0, 0)

        register_visualizer("custom_test", CustomViz)
        viz = get_visualizer("custom_test")
        assert viz.name == "custom_test"


class TestVisualizerOutputs:
    @pytest.fixture
    def audio_data(self):
        return NormalizedAudio(
            energy=0.7, bass=0.8, mids=0.5, treble=0.3, flux=0.6, centroid=0.4
        )

    @pytest.fixture
    def silent_data(self):
        return NormalizedAudio(
            energy=0.0, bass=0.0, mids=0.0, treble=0.0, flux=0.0, centroid=0.0
        )

    @pytest.mark.parametrize("effect", ["spectrum", "pulse", "ambient", "rainbow", "beats"])
    def test_render_returns_rgb_tuple(self, effect, audio_data):
        viz = get_visualizer(effect)
        result = viz.render(audio_data)

        assert isinstance(result, tuple)
        assert len(result) == 3
        for channel in result:
            assert 0 <= channel <= 255

    @pytest.mark.parametrize("effect", ["spectrum", "pulse", "ambient", "rainbow", "beats"])
    def test_render_silent_is_low(self, effect, silent_data):
        viz = get_visualizer(effect)
        r, g, b = viz.render(silent_data)
        assert r + g + b < 30
