from abc import ABC, abstractmethod

from audionyx.audio.filters import NormalizedAudio


class BaseVisualizer(ABC):
    name: str = "base"
    description: str = ""

    @abstractmethod
    def render(self, audio: NormalizedAudio) -> tuple[int, int, int]:
        ...
