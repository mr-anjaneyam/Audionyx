import numpy as np

from audionyx.audio.fft import FFTProcessor, FFTResult, FrequencyBands
from audionyx.audio.beat_detection import BeatDetector
from audionyx.audio.filters import AudioFilter, ColorSmoother


class TestFFTProcessor:
    def test_process_returns_fft_result(self, sample_mono):
        proc = FFTProcessor(sample_rate=48000)
        result = proc.process(sample_mono)

        assert isinstance(result, FFTResult)
        assert isinstance(result.bands, FrequencyBands)
        assert result.energy > 0
        assert len(result.spectrum) > 0

    def test_process_silent_signal(self, silent_mono):
        proc = FFTProcessor(sample_rate=48000)
        result = proc.process(silent_mono)

        assert result.energy == 0.0
        assert result.bands.bass == 0.0

    def test_frequency_bands_non_negative(self, sample_mono):
        proc = FFTProcessor(sample_rate=48000)
        result = proc.process(sample_mono)

        assert result.bands.bass >= 0
        assert result.bands.mids >= 0
        assert result.bands.treble >= 0

    def test_spectral_centroid_positive(self, sample_mono):
        proc = FFTProcessor(sample_rate=48000)
        result = proc.process(sample_mono)

        assert result.spectral_centroid >= 0


class TestBeatDetector:
    def test_first_frame_flux_is_zero(self, sample_mono):
        detector = BeatDetector()
        proc = FFTProcessor(sample_rate=48000)
        result = proc.process(sample_mono)

        flux = detector.compute_spectral_flux(result)
        assert flux == 0.0

    def test_flux_detects_change(self, sample_mono, silent_mono):
        detector = BeatDetector()
        proc = FFTProcessor(sample_rate=48000)

        result1 = proc.process(silent_mono)
        detector.compute_spectral_flux(result1)

        result2 = proc.process(sample_mono)
        flux = detector.compute_spectral_flux(result2)
        assert flux > 0

    def test_transient_detection(self):
        detector = BeatDetector()

        transient = detector.detect_transient(1000, 500)
        assert transient == 500

        transient = detector.detect_transient(200, 500)
        assert transient == 0


class TestAudioFilter:
    def test_normalize_returns_values(self):
        filt = AudioFilter()
        result = filt.normalize(
            energy=5000, bass=3000, mids=2000, treble=1000, flux=500, centroid=2000
        )
        assert 0 <= result.energy <= 10
        assert 0 <= result.bass <= 10
        assert 0 <= result.mids <= 10

    def test_rolling_max_adapts(self):
        filt = AudioFilter()
        for _ in range(100):
            filt.normalize(
                energy=10000, bass=8000, mids=5000, treble=3000, flux=2000, centroid=4000
            )

        result = filt.normalize(
            energy=10000, bass=8000, mids=5000, treble=3000, flux=2000, centroid=4000
        )
        assert 0.5 < result.energy < 2.0


class TestColorSmoother:
    def test_smooth_converges(self):
        smoother = ColorSmoother()
        for _ in range(100):
            r, g, b = smoother.smooth(255, 128, 64)

        assert abs(r - 255) < 5
        assert abs(g - 128) < 5
        assert abs(b - 64) < 5

    def test_smooth_starts_at_zero(self):
        smoother = ColorSmoother()
        r, g, b = smoother.smooth(255, 255, 255)
        assert r < 255
        assert g < 255
        assert b < 255
