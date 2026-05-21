from dataclasses import dataclass, field

from audionyx.utils.math_utils import rolling_max_update, normalize


@dataclass
class NormalizedAudio:
    energy: float = 0.0
    bass: float = 0.0
    mids: float = 0.0
    treble: float = 0.0
    flux: float = 0.0
    centroid: float = 0.0


class AudioFilter:
    def __init__(self, decay: float = 0.995, centroid_decay: float = 0.999):
        self._decay = decay
        self._centroid_decay = centroid_decay

        self._rolling_energy: float = 1000.0
        self._rolling_bass: float = 1000.0
        self._rolling_mids: float = 1000.0
        self._rolling_treble: float = 1000.0
        self._rolling_flux: float = 1000.0
        self._rolling_centroid: float = 2000.0

    def normalize(
        self,
        energy: float,
        bass: float,
        mids: float,
        treble: float,
        flux: float,
        centroid: float,
    ) -> NormalizedAudio:
        self._rolling_energy = rolling_max_update(self._rolling_energy, energy, self._decay)
        self._rolling_bass = rolling_max_update(self._rolling_bass, bass, self._decay)
        self._rolling_mids = rolling_max_update(self._rolling_mids, mids, self._decay)
        self._rolling_treble = rolling_max_update(self._rolling_treble, treble, self._decay)
        self._rolling_flux = rolling_max_update(self._rolling_flux, flux, self._decay)
        self._rolling_centroid = rolling_max_update(
            self._rolling_centroid, centroid, self._centroid_decay
        )

        return NormalizedAudio(
            energy=normalize(energy, self._rolling_energy),
            bass=normalize(bass, self._rolling_bass),
            mids=normalize(mids, self._rolling_mids),
            treble=normalize(treble, self._rolling_treble),
            flux=normalize(flux, self._rolling_flux),
            centroid=normalize(centroid, self._rolling_centroid),
        )


class ColorSmoother:
    def __init__(self, attack_r: float = 0.30, attack_g: float = 0.26, attack_b: float = 0.22):
        self.pr: float = 0.0
        self.pg: float = 0.0
        self.pb: float = 0.0
        self._attack_r = attack_r
        self._attack_g = attack_g
        self._attack_b = attack_b

    def smooth(self, r: int, g: int, b: int) -> tuple[int, int, int]:
        self.pr = int(self.pr + (r - self.pr) * self._attack_r)
        self.pg = int(self.pg + (g - self.pg) * self._attack_g)
        self.pb = int(self.pb + (b - self.pb) * self._attack_b)
        return (self.pr, self.pg, self.pb)
