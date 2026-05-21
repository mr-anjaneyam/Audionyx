from audionyx.visualizers.base import BaseVisualizer
from audionyx.audio.filters import NormalizedAudio
from audionyx.utils.math_utils import clamp


class RainbowVisualizer(BaseVisualizer):
    name = "rainbow"
    description = "Party RGB with hyper-colorful energetic transitions"

    def render(self, audio: NormalizedAudio) -> tuple[int, int, int]:
        dominant = max(audio.bass, audio.mids, audio.treble)
        intensity = min(1.0, (audio.flux * 0.7 + audio.energy * 0.5) * 1.5)

        if dominant == audio.bass:
            r = clamp(255 * intensity)
            g = clamp(80 * intensity)
            b = clamp(20 * intensity)
        elif dominant == audio.mids:
            r = clamp(60 * intensity)
            g = clamp(255 * intensity)
            b = clamp(80 * intensity)
        else:
            r = clamp(80 * intensity)
            g = clamp(120 * intensity)
            b = clamp(255 * intensity)

        return (r, g, b)
