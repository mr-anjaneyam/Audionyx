import copy
import os
from pathlib import Path

import yaml

from audionyx.config.defaults import DEFAULT_CONFIG
from audionyx.utils.logger import get_logger

logger = get_logger()

CONFIG_FILENAME = "audionyx.yaml"
CONFIG_SEARCH_PATHS = [
    Path.cwd(),
    Path.home() / ".config" / "audionyx",
    Path.home(),
]


def _deep_merge(base: dict, override: dict) -> dict:
    result = copy.deepcopy(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def _find_config_file() -> Path | None:
    for search_path in CONFIG_SEARCH_PATHS:
        config_path = search_path / CONFIG_FILENAME
        if config_path.exists():
            return config_path
    return None


def load_config(config_path: str | None = None) -> dict:
    config = copy.deepcopy(DEFAULT_CONFIG)

    if config_path:
        path = Path(config_path)
    else:
        path = _find_config_file()

    if path and path.exists():
        logger.info(f"Loading config from {path}")
        with open(path, "r") as f:
            user_config = yaml.safe_load(f) or {}
        config = _deep_merge(config, user_config)
    else:
        logger.debug("No config file found, using defaults")

    return config


def save_config(config: dict, config_path: str | None = None) -> Path:
    if config_path:
        path = Path(config_path)
    else:
        path = Path.home() / ".config" / "audionyx" / CONFIG_FILENAME

    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)

    logger.info(f"Config saved to {path}")
    return path


class Settings:
    def __init__(self, config: dict | None = None):
        self._config = config or load_config()

    @property
    def audio(self) -> dict:
        return self._config["audio"]

    @property
    def visualizer(self) -> dict:
        return self._config["visualizer"]

    @property
    def ble(self) -> dict:
        return self._config["ble"]

    @property
    def smoothing(self) -> dict:
        return self._config["smoothing"]

    @property
    def debug(self) -> bool:
        return self._config.get("debug", False)

    @property
    def raw(self) -> dict:
        return self._config

    def update(self, overrides: dict) -> None:
        self._config = _deep_merge(self._config, overrides)
