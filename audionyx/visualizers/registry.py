from audionyx.visualizers.base import BaseVisualizer
from audionyx.visualizers.spectrum import SpectrumVisualizer
from audionyx.visualizers.pulse import PulseVisualizer
from audionyx.visualizers.ambient import AmbientVisualizer
from audionyx.visualizers.rainbow import RainbowVisualizer
from audionyx.visualizers.beats import BeatsVisualizer


_registry: dict[str, type[BaseVisualizer]] = {}


def _auto_register() -> None:
    for cls in [
        SpectrumVisualizer,
        PulseVisualizer,
        AmbientVisualizer,
        RainbowVisualizer,
        BeatsVisualizer,
    ]:
        _registry[cls.name] = cls


_auto_register()


def register_visualizer(name: str, cls: type[BaseVisualizer]) -> None:
    _registry[name] = cls


def get_visualizer(name: str) -> BaseVisualizer:
    if name not in _registry:
        available = ", ".join(_registry.keys())
        raise ValueError(f"Unknown visualizer '{name}'. Available: {available}")
    return _registry[name]()


def list_visualizers() -> list[dict]:
    return [
        {"name": cls.name, "description": cls.description}
        for cls in _registry.values()
    ]
