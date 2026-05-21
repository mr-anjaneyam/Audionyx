from audionyx.visualizers.base import BaseVisualizer
from audionyx.audio.filters import NormalizedAudio
from audionyx.utils.math_utils import clamp


class AmbientVisualizer(BaseVisualizer):
    name = "ambient"
    description = "Vocal and acoustic mode with smooth colorful ambience"

    def render(self, audio: NormalizedAudio) -> tuple[int, int, int]:
        intensity = min(1.0, (audio.mids * 0.9 + audio.treble * 0.6 + audio.flux * 0.4) * 1.3)

        r = clamp(intensity * 120)
        g = clamp(intensity * 255)
        b = clamp(intensity * 220)

        return (r, g, b)
