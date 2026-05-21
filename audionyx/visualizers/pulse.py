from audionyx.visualizers.base import BaseVisualizer
from audionyx.audio.filters import NormalizedAudio
from audionyx.utils.math_utils import clamp


class PulseVisualizer(BaseVisualizer):
    name = "pulse"
    description = "Bass-only deep pulses for EDM, Trap, Hip-Hop"

    def render(self, audio: NormalizedAudio) -> tuple[int, int, int]:
        intensity = min(1.0, audio.bass * 1.4 + audio.energy * 0.2)

        r = clamp(intensity * 255 * 1.8)
        g = clamp(intensity * 255 * 0.4)
        b = clamp(intensity * 255 * 0.08)

        return (r, g, b)
