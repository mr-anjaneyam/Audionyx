from audionyx.visualizers.base import BaseVisualizer
from audionyx.audio.filters import NormalizedAudio
from audionyx.utils.math_utils import clamp, palette_lookup


class BeatsVisualizer(BaseVisualizer):
    name = "beats"
    description = "Strong beat differentiation with sharp pulses and drops"

    def render(self, audio: NormalizedAudio) -> tuple[int, int, int]:
        intensity = min(1.0, (audio.flux * 1.3 + audio.bass * 0.6 + audio.energy * 0.25) * 1.4)

        r, g, b = palette_lookup(audio.centroid)

        r = clamp(r * intensity)
        g = clamp(g * intensity)
        b = clamp(b * intensity)

        return (r, g, b)
