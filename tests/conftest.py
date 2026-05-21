import numpy as np
import pytest


@pytest.fixture
def sample_mono():
    """Generate a synthetic mono audio signal (440Hz sine wave)."""
    sample_rate = 48000
    duration = 2048 / sample_rate
    t = np.linspace(0, duration, 2048, endpoint=False)
    signal = (np.sin(2 * np.pi * 440 * t) * 16000).astype(np.int16)
    return signal


@pytest.fixture
def silent_mono():
    """Generate a silent audio buffer."""
    return np.zeros(2048, dtype=np.int16)
