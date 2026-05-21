# Developer Guide

## Development Setup

```bash
git clone https://github.com/mr-anjaneyam/audionyx.git
cd audionyx
python -m venv venv
venv\Scripts\activate
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest
pytest -v                    # verbose
pytest tests/test_audio.py   # specific file
pytest -k "test_clamp"       # specific test
```

## Code Style

The project uses:
- **black** for formatting
- **ruff** for linting
- **isort** for import sorting

```bash
black audionyx/ tests/
ruff check audionyx/ tests/
isort audionyx/ tests/
```

## Creating a Custom Visualizer

```python
from audionyx.visualizers.base import BaseVisualizer
from audionyx.audio.filters import NormalizedAudio
from audionyx.utils.math_utils import clamp

class MyVisualizer(BaseVisualizer):
    name = "my_effect"
    description = "My custom effect"

    def render(self, audio: NormalizedAudio) -> tuple[int, int, int]:
        r = clamp(audio.bass * 255)
        g = clamp(audio.mids * 255)
        b = clamp(audio.treble * 255)
        return (r, g, b)
```

Register it:

```python
from audionyx.visualizers.registry import register_visualizer
register_visualizer("my_effect", MyVisualizer)
```

## Creating a Device Adapter

```python
from audionyx.ble.devices import GenericBLEDevice

class MyLEDStrip(GenericBLEDevice):
    def __init__(self, address: str):
        super().__init__(
            address=address,
            char_uuid="your-uuid-here",
            device_name="My LED Strip",
        )
```

## Project Conventions

- All visualizers subclass `BaseVisualizer`
- All device adapters subclass `LEDDevice`
- Config uses YAML with deep-merge semantics
- Logging via `audionyx.utils.logger.get_logger()`
- Math utilities centralized in `math_utils.py`
