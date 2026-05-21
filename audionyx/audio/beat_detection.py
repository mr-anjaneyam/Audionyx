import numpy as np

from audionyx.audio.fft import FFTResult


class BeatDetector:
    def __init__(self):
        self._previous_spectrum: np.ndarray | None = None

    def compute_spectral_flux(self, result: FFTResult) -> float:
        if self._previous_spectrum is None:
            self._previous_spectrum = result.spectrum.copy()
            return 0.0

        diff = result.spectrum - self._previous_spectrum
        flux = float(np.sum(diff[diff > 0]))
        self._previous_spectrum = result.spectrum.copy()
        return flux

    def detect_transient(self, current_energy: float, previous_energy: float) -> float:
        return max(0.0, current_energy - previous_energy)
