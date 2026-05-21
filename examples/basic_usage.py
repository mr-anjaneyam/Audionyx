"""Basic Audionyx usage: run the visualizer programmatically."""

from audionyx.main import Audionyx
from audionyx.config.settings import Settings

# Create settings with overrides
settings = Settings()
settings.update({
    "visualizer": {"mode": "spectrum", "fps": 60},
    "ble": {"address": "BE:27:F7:00:2C:C6"},
})

# Run
nyx = Audionyx(settings=settings)
nyx.run()
