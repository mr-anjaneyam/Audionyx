"""Example: Creating and registering a custom visualizer."""

from audionyx.visualizers.base import BaseVisualizer
from audionyx.visualizers.registry import register_visualizer
from audionyx.audio.filters import NormalizedAudio
from audionyx.utils.math_utils import clamp


class FireVisualizer(BaseVisualizer):
    """A fire-themed visualizer that maps bass to red/orange flames."""

    name = "fire"
    description = "Fire effect with bass-driven red/orange flames"

    def render(self, audio: NormalizedAudio) -> tuple[int, int, int]:
        # Bass drives the flame intensity
        flame = audio.bass ** 1.3
        flicker = audio.flux * 0.5

        intensity = min(1.0, flame * 1.5 + flicker + audio.energy * 0.2)

        # Fire colors: red core, orange/yellow tips
        r = clamp(255 * intensity)
        g = clamp(80 * intensity * (0.3 + audio.mids * 0.7))
        b = clamp(10 * intensity * audio.treble)

        return (r, g, b)


# Register the visualizer
register_visualizer("fire", FireVisualizer)

# Now you can use it:
#   audionyx run --effect fire --address XX:XX:XX:XX:XX:XX
#
# Or programmatically:
#   from audionyx.visualizers.registry import get_visualizer
#   viz = get_visualizer("fire")
