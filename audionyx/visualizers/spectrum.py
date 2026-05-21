from audionyx.visualizers.base import BaseVisualizer
from audionyx.audio.filters import NormalizedAudio
from audionyx.utils.math_utils import clamp, palette_lookup


class SpectrumVisualizer(BaseVisualizer):
    name = "spectrum"
    description = "Cinematic spectrum analyzer, bass-dominant with mood palette"

    def render(self, audio: NormalizedAudio) -> tuple[int, int, int]:
        bass_power = audio.bass ** 1.2

        intensity = (
            bass_power * 1.8
            + audio.flux * 0.4
            + audio.mids * 0.08
            + audio.treble * 0.05
            + audio.energy * 0.15
        )
        intensity = min(1.0, intensity * 1.25)

        mood = min(1.0, audio.centroid * 0.55 + audio.treble * 0.25 + audio.mids * 0.2)

        r, g, b = palette_lookup(mood)

        r = clamp(r + bass_power * 180)
        g = clamp(g + bass_power * 55)
        b = clamp(b - bass_power * 80)

        if audio.bass > 0.82:
            r = clamp(r * 1.7)
            g = clamp(g * 1.25)

        r = clamp(r * intensity)
        g = clamp(g * intensity)
        b = clamp(b * intensity)

        return (r, g, b)
