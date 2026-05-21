import numpy as np


def clamp(x: float, low: int = 0, high: int = 255) -> int:
    return max(low, min(high, int(x)))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


PALETTE = [
    (0, 0, 20),
    (0, 80, 180),
    (0, 180, 120),
    (180, 220, 0),
    (255, 120, 0),
    (255, 40, 0),
    (255, 255, 220),
]


def palette_lookup(x: float, palette: list[tuple] | None = None) -> tuple[int, int, int]:
    palette = palette or PALETTE
    x = max(0.0, min(1.0, x))
    scaled = x * (len(palette) - 1)
    i = int(scaled)
    frac = scaled - i

    if i >= len(palette) - 1:
        return palette[-1]

    c1 = palette[i]
    c2 = palette[i + 1]

    return (
        clamp(lerp(c1[0], c2[0], frac)),
        clamp(lerp(c1[1], c2[1], frac)),
        clamp(lerp(c1[2], c2[2], frac)),
    )


def normalize(value: float, rolling_max: float) -> float:
    if rolling_max <= 0:
        return 0.0
    return value / rolling_max


def rolling_max_update(current_max: float, new_value: float, decay: float = 0.995) -> float:
    return max(current_max * decay, new_value)


def apply_silence_gate(r: int, g: int, b: int, threshold: int = 10) -> tuple[int, int, int]:
    if r < threshold and g < threshold and b < threshold:
        return (0, 0, 0)
    return (r, g, b)
