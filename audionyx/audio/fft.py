from dataclasses import dataclass

import numpy as np


@dataclass
class FrequencyBands:
    bass: float = 0.0
    mids: float = 0.0
    treble: float = 0.0


@dataclass
class FFTResult:
    spectrum: np.ndarray = None
    bands: FrequencyBands = None
    energy: float = 0.0
    spectral_centroid: float = 0.0

    def __post_init__(self):
        if self.bands is None:
            self.bands = FrequencyBands()
        if self.spectrum is None:
            self.spectrum = np.array([])


class FFTProcessor:
    def __init__(self, sample_rate: int = 48000):
        self.sample_rate = sample_rate
        self._freqs: np.ndarray | None = None

    def process(self, mono: np.ndarray) -> FFTResult:
        spectrum = np.abs(np.fft.rfft(mono))

        if self._freqs is None or len(self._freqs) != len(spectrum):
            self._freqs = np.fft.rfftfreq(len(mono), 1 / self.sample_rate)

        bands = FrequencyBands(
            bass=float(np.average(spectrum[2:20])),
            mids=float(np.average(spectrum[20:90])),
            treble=float(np.average(spectrum[90:250])),
        )

        energy = float(np.average(np.abs(mono)))

        fft_sum = np.sum(spectrum)
        centroid = float(np.sum(self._freqs * spectrum) / (fft_sum + 1)) if fft_sum > 0 else 0.0

        return FFTResult(
            spectrum=spectrum,
            bands=bands,
            energy=energy,
            spectral_centroid=centroid,
        )
